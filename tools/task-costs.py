#!/usr/bin/env python3
"""task-costs.py - write docs/COSTS.json from the worker session transcripts.

Why this file exists. The metrics row could report a done row's minutes (2.26 to 20.09) and nothing else, because
tokens never reach the ledger: the ledger holds id, status and wall time, and that is all. The number was never
missing - every worker session writes <git-common-dir>/plan-sessions/<row>/<timestamp>.jsonl and each assistant
message in it carries a usage block (input, output, cacheRead, cacheWrite, totalTokens and the runtime's own cost).
It was simply unread. This file reads it and writes the three columns the ledger cannot hold.

Three rules, each of which is a check rather than a promise:

  1. A transcript with no usage block is a REFUSAL BY NAME, never a zero. A zero would read as "this row was free",
     which is a different claim from "nobody recorded what it cost".
  2. The price is a DECLARED CONSTANT with a source and a date (PRICE / PRICE_SOURCE / PRICE_DATE below), and every
     real run re-derives the cost and compares it with the runtime's own `cost.total`. A drift over 2% refuses the
     row by name, because a stale price silently misprices every row written after the provider changed it.
  3. minutes come from the ledger when the ledger measured them, and from the transcript's own timestamps when it
     did not - and which one was used is printed, so the two are never confused.

tokens_in counts every prompt token the requests carried (uncached input + cache reads + cache writes), because
that is what the provider bills for; cache reads are broken out so the figure can be audited against a different
price table later.

Usage:
  python tools/task-costs.py                  price every row that has a transcript, write docs/COSTS.json
  python tools/task-costs.py --dry            print the table, write nothing
  python tools/task-costs.py --only <row>     one row
  python tools/task-costs.py --selftest       synthetic transcripts, known usage, one refusal per rule

Exit 0 = every row priced and written. Exit 1 = a named refusal (no usage block, price drift, a ledger-done row
with no transcript). Exit 2 = an argument or path a run cannot start from.
"""
import argparse
import datetime
import glob
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

# USD per MILLION tokens. Declared, not guessed: see PRICE_SOURCE. A real run re-derives the cost of every
# transcript from these numbers and compares it with the runtime's own cost.total (see TOL).
PRICE = {'input': 0.15, 'cacheRead': 0.003, 'cacheWrite': 0.0, 'output': 0.60}
PRICE_DATE = '2026-12-04'
PRICE_SOURCE = (
    'derived 2026-12-04 from the per-request usage.cost block the runtime writes into every worker transcript '
    '(<git-common-dir>/plan-sessions/*/*.jsonl): input $0.15/M, cache read $0.003/M, cache write $0/M, output '
    '$0.60/M for deepseek/deepseek-v4-flash-vision-exp. Every run re-derives the cost from these rates and refuses '
    'a transcript whose recorded total disagrees by more than TOL, so a provider price change cannot go unnoticed.')

# A disagreement under this fraction is float noise; over it, the declared price is stale for that row.
TOL = 0.02

FIELDS = ('input', 'output', 'cacheRead', 'cacheWrite')


class NoUsage(Exception):
    """One transcript, named, that cannot be priced."""

    def __init__(self, path):
        self.path = path
        super(NoUsage, self).__init__(
            '%s: no usage block (no assistant message carries one), so this transcript cannot be priced - '
            'a zero here would read as "free", which is a claim nobody made' % path)


def git_dir(root):
    """The repository's common git directory - the one all worktrees share, where plan-sessions/ lives."""
    try:
        p = subprocess.run(['git', '-C', root, 'rev-parse', '--git-common-dir'],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
        raw = p.stdout.decode('utf-8', 'replace').strip()
    except (OSError, subprocess.SubprocessError):
        return None
    if p.returncode != 0 or not raw:
        return None
    return os.path.realpath(os.path.join(root, raw))


def sessions_root(root):
    g = git_dir(root)
    return os.path.join(g, 'plan-sessions') if g else None


def main_tree(root):
    """The checkout that owns the common git dir; a worktree's ledger lives there, not here."""
    g = git_dir(root)
    return os.path.dirname(g) if g and os.path.basename(g) == '.git' else None


def resolve_ledger(root, ledger):
    """The ledger this tool reads minutes from, announced, with the worktree fallback said out loud."""
    path = ledger if os.path.isabs(ledger) else os.path.join(root, ledger)
    if os.path.exists(path):
        return path, 'as given'
    other = main_tree(root)
    if other:
        alt = os.path.join(other, ledger.replace('/', os.sep))
        if os.path.exists(alt):
            return alt, 'fallback: this checkout is a worktree, so the driver\'s ledger is in the main tree'
    return None, 'missing (%s)' % path


def ledger_rows(ledger):
    """id -> {'status', 'minutes'} for every row the ledger knows, or {} when there is no ledger."""
    rows = {}
    if not ledger or not os.path.exists(ledger):
        return rows
    con = sqlite3.connect(ledger)
    try:
        for rid, status, minutes in con.execute('select id, status, minutes from plan_rows'):
            rows[rid] = {'status': status, 'minutes': minutes}
    except sqlite3.Error:
        return {}
    finally:
        con.close()
    return rows


def declared_usd(tot):
    """The cost these token counts have at the declared price. One place computes it, so no caller can drift."""
    return sum(tot[k] * PRICE[k] for k in FIELDS) / 1e6


def parse_ts(text):
    try:
        return datetime.datetime.fromisoformat(text.replace('Z', '+00:00'))
    except (AttributeError, ValueError):
        return None


def scan(path):
    """One transcript -> token totals, its recorded cost, its request count and its time span."""
    tot = dict((k, 0) for k in FIELDS)
    recorded, requests = 0.0, 0
    stamps = []
    with open(path, encoding='utf-8', errors='replace') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue                                  # a truncated last line of a live session is not a refusal
            stamp = parse_ts(rec.get('timestamp'))
            if stamp:
                stamps.append(stamp)
            if rec.get('type') != 'message':
                continue
            usage = (rec.get('message') or {}).get('usage')
            if not usage:
                continue
            requests += 1
            for k in FIELDS:
                tot[k] += int(usage.get(k) or 0)
            recorded += float((usage.get('cost') or {}).get('total') or 0.0)
    if not requests:
        raise NoUsage(path)
    span = None
    if len(stamps) > 1:
        span = (max(stamps) - min(stamps)).total_seconds() / 60.0
    return {'tokens': tot, 'recorded': recorded, 'requests': requests, 'span_minutes': span}


def collect(root, sessions, ledger, only=None):
    """Price every row that has transcripts. Returns (costs, problems, notes); any problem is a refusal."""
    costs, problems, notes = {}, [], []
    if not os.path.isdir(sessions):
        return {}, ['sessions directory is missing: %s' % sessions], notes
    rows = ledger_rows(ledger)
    day = datetime.date.today().isoformat()
    priced = set()
    for name in sorted(os.listdir(sessions)):
        directory = os.path.join(sessions, name)
        if not os.path.isdir(directory) or (only and name != only):
            continue
        files = sorted(glob.glob(os.path.join(directory, '*.jsonl')))
        if not files:
            continue
        tot = dict((k, 0) for k in FIELDS)
        recorded, requests, spans = 0.0, 0, []
        for path in files:
            try:
                one = scan(path)
            except NoUsage as exc:
                problems.append(str(exc))
                continue
            for k in FIELDS:
                tot[k] += one['tokens'][k]
            recorded += one['recorded']
            requests += one['requests']
            if one['span_minutes'] is not None:
                spans.append(one['span_minutes'])
            cost = declared_usd(one['tokens'])
            if one['recorded'] > 0 and abs(cost - one['recorded']) > TOL * one['recorded']:
                problems.append(
                    '%s: the declared price gives $%.6f and the transcript records $%.6f (%.1f%% apart) - '
                    're-read PRICE against its source before writing this row'
                    % (path, cost, one['recorded'], 100.0 * (cost - one['recorded']) / one['recorded']))
        if not requests:
            continue
        priced.add(name)
        known = rows.get(name) or {}
        minutes, source = known.get('minutes'), 'ledger'
        if minutes is None and spans:
            minutes, source = round(max(spans), 2), 'transcript span'
        costs[name] = {
            'tokens_in': tot['input'] + tot['cacheRead'] + tot['cacheWrite'],
            'tokens_out': tot['output'],
            'cost_usd': round(declared_usd(tot), 6),
            'minutes': minutes,
            'cache_read_tokens': tot['cacheRead'],
            'cache_write_tokens': tot['cacheWrite'],
            'requests': requests,
            'recorded_cost_usd': round(recorded, 6),
            'status': known.get('status'),
            'minutes_source': source,
            'as_of': day,
        }
        notes.append('%-40s %4d req  in %10d  out %9d  $%8.6f  %6s min (%s)'
                     % (name, requests, costs[name]['tokens_in'], costs[name]['tokens_out'],
                        costs[name]['cost_usd'],
                        '%.2f' % minutes if minutes is not None else '-', source))
    for rid, row in sorted(rows.items()):
        if row.get('status') == 'done' and rid not in priced and not only:
            problems.append('the ledger says done and there is no transcript to price: %s (%s)'
                            % (rid, os.path.join(sessions, rid)))
    return costs, problems, notes


def save(path, costs):
    directory = os.path.dirname(path)
    if directory:
        os.makedirs(directory, exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(costs, f, indent=1, sort_keys=True)
        f.write('\n')


# --- selftest ------------------------------------------------------------------------------------------------
# Two rows with known usage, one transcript with no usage block, one whose recorded cost disagrees with the
# declared price by 10x. Each is a claim this tool makes, so each is a check here.
def synthetic(path, usages, start='2026-12-04T10:00:00.000Z', step=60):
    stamps = []
    base = parse_ts(start)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(json.dumps({'type': 'session', 'id': 'synthetic',
                            'timestamp': start}) + '\n')
        for i, usage in enumerate(usages):
            stamp = (base + datetime.timedelta(seconds=step * i)).isoformat().replace('+00:00', 'Z')
            stamps.append(stamp)
            f.write(json.dumps({'type': 'message', 'timestamp': stamp,
                                'message': {'role': 'assistant', 'usage': usage}}) + '\n')
    return stamps


def usage_block(i, o, cr=0, cw=0, scale=1.0):
    cost = declared_usd({'input': i, 'output': o, 'cacheRead': cr, 'cacheWrite': cw}) * scale
    return {'input': i, 'output': o, 'cacheRead': cr, 'cacheWrite': cw,
            'totalTokens': i + o + cr + cw, 'reasoningTokens': 0, 'cost': {'total': cost}}


def selftest():
    d = tempfile.mkdtemp(prefix='task-costs-')
    ok = True

    def check(name, cond, detail=''):
        nonlocal ok
        print(('PASS ' if cond else 'FAIL ') + name + (('  ' + detail) if detail and not cond else ''))
        ok = ok and bool(cond)

    try:
        sessions = os.path.join(d, 'plan-sessions')
        out = os.path.join(d, 'docs', 'COSTS.json')
        # row-a: 1M input + 1M output at the declared price = $0.15 + $0.60 = $0.75, two requests, ledger minutes.
        synthetic(os.path.join(sessions, 'row-a', 'a.jsonl'),
                  [usage_block(600000, 400000), usage_block(400000, 600000)])
        # row-b: 2M input + 1M cache read = $0.30 + $0.003 = $0.303, and NO ledger row -> minutes from the transcript
        # span, which is 10 minutes when the two stamps are 600 s apart.
        synthetic(os.path.join(sessions, 'row-b', 'b.jsonl'),
                  [usage_block(1000000, 0), usage_block(1000000, 0, cr=1000000)], step=600)
        # row-c: a transcript with no usage block at all.
        synthetic(os.path.join(sessions, 'row-c', 'c.jsonl'), [])
        # row-d: recorded cost 10x the declared price.
        synthetic(os.path.join(sessions, 'row-d', 'd.jsonl'), [usage_block(1000, 1000, scale=10.0)])

        db = os.path.join(d, 'plan-state.db')
        con = sqlite3.connect(db)
        con.execute('create table plan_rows (id text, status text, minutes real)')
        con.executemany('insert into plan_rows values (?,?,?)',
                        [('row-a', 'done', 3.5), ('row-b', 'done', None), ('row-e', 'done', 7.0)])
        con.commit()
        con.close()

        costs, problems, notes = collect(d, sessions, db)
        text = '\n'.join(problems)
        check('row-a priced from tokens at the declared price', costs.get('row-a', {}).get('cost_usd') == 0.75,
              repr(costs.get('row-a')))
        check('row-a tokens_in / tokens_out', costs.get('row-a', {}).get('tokens_in') == 1000000
              and costs.get('row-a', {}).get('tokens_out') == 1000000, repr(costs.get('row-a')))
        check('row-a minutes from the ledger', costs.get('row-a', {}).get('minutes') == 3.5
              and costs.get('row-a', {}).get('minutes_source') == 'ledger', repr(costs.get('row-a')))
        check('row-b counts cache reads as input tokens', costs.get('row-b', {}).get('tokens_in') == 3000000,
              repr(costs.get('row-b')))
        check('row-b cost includes the cache-read rate', costs.get('row-b', {}).get('cost_usd') == 0.303,
              repr(costs.get('row-b')))
        check('row-b minutes fall back to the transcript span',
              costs.get('row-b', {}).get('minutes') == 10.0
              and costs.get('row-b', {}).get('minutes_source') == 'transcript span', repr(costs.get('row-b')))
        check('a transcript with no usage block is refused by name',
              'row-c' in text and 'no usage block' in text, text)
        check('a recorded cost that disagrees with the price is refused by name',
              'row-d' in text and 'declared price' in text, text)
        check('a ledger-done row with no transcript is refused by name',
              'row-e' in text and 'no transcript to price' in text, text)
        check('nothing is written while a row is refused', not os.path.exists(out))
        # One line per row that could be priced: row-c has no usage block, so it never reaches the table.
        priced_lines = [n.split()[0] for n in notes]
        check('the table prints one line per priced row', priced_lines == ['row-a', 'row-b', 'row-d'],
              repr(priced_lines))

        # Drop the two offending rows and the unpriced one: the file must then appear with the four columns
        # check-task-set.py reads, and with the values the synthetic usage implies.
        for gone in ('row-c', 'row-d', 'row-e'):
            if gone == 'row-e':
                con = sqlite3.connect(db)
                con.execute("delete from plan_rows where id = 'row-e'")
                con.commit()
                con.close()
            else:
                shutil.rmtree(os.path.join(sessions, gone))
        costs, problems, notes = collect(d, sessions, db)
        check('a clean set has no problem', not problems, '\n'.join(problems))
        save(out, costs)
        written = json.loads(open(out, encoding='utf-8').read())
        check('docs/COSTS.json is written where asked', os.path.basename(out) == 'COSTS.json' and os.path.exists(out))
        check('every written row carries tokens_in, tokens_out, cost_usd and minutes',
              all(k in written.get(r, {}) for r in written
                  for k in ('tokens_in', 'tokens_out', 'cost_usd', 'minutes')), json.dumps(written, indent=1))
        check('cost_usd is a number, never null', all(isinstance(v.get('cost_usd'), float) for v in written.values()),
              json.dumps(written, indent=1))
        check('the round trip reproduces the same numbers',
              written.get('row-a', {}).get('cost_usd') == 0.75 and written.get('row-b', {}).get('cost_usd') == 0.303,
              json.dumps(written, indent=1))
    finally:
        shutil.rmtree(d, ignore_errors=True)
    print('task-costs: selftest %s' % ('ok' if ok else 'FAILED'))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description='Price each completed plan row from its worker session transcript.')
    ap.add_argument('--root', default=ROOT, help='the repository (default: the one holding tools/)')
    ap.add_argument('--sessions', help='the transcript tree (default: <git-common-dir>/plan-sessions)')
    ap.add_argument('--ledger', default='logs/plan-state.db', help='ledger for minutes (default logs/plan-state.db)')
    ap.add_argument('--out', default='docs/COSTS.json', help='where to write (default docs/COSTS.json)')
    ap.add_argument('--only', help='price just this row')
    ap.add_argument('--dry', action='store_true', help='print the table, write nothing')
    ap.add_argument('--selftest', action='store_true', help='prove the tool on synthetic transcripts')
    a = ap.parse_args()
    if a.selftest:
        return selftest()

    root = os.path.abspath(a.root)
    sessions = a.sessions or sessions_root(root)
    if not sessions:
        print('task-costs: cannot find the transcript tree: %s is not a git checkout' % root)
        return 2
    ledger, why = resolve_ledger(root, a.ledger)
    out = a.out if os.path.isabs(a.out) else os.path.join(root, a.out)
    print('task-costs: sessions %s' % sessions)
    print('task-costs: ledger   %s' % (ledger or why))
    print('task-costs: price    %s' % ', '.join('%s $%.4f/M' % (k, PRICE[k]) for k in FIELDS) + '  (%s)' % PRICE_DATE)

    costs, problems, notes = collect(root, sessions, ledger, a.only)
    for line in notes:
        print('  ' + line)
    if problems:
        for p in problems:
            print('  FAIL ' + p)
        print('task-costs: %d problem(s) - docs/COSTS.json was not written' % len(problems))
        return 1
    if not costs:
        print('task-costs: no row has a transcript under %s' % sessions)
        return 1
    if a.dry:
        print('task-costs: dry - %d row(s) priced, nothing written' % len(costs))
        return 0
    save(out, costs)
    drift = max(abs(v['cost_usd'] - v['recorded_cost_usd']) for v in costs.values())
    print('task-costs: wrote %s - %d row(s), $%.6f total, largest declared-vs-recorded gap $%.6f'
          % (os.path.relpath(out, root), len(costs), sum(v['cost_usd'] for v in costs.values()), drift))
    return 0


if __name__ == '__main__':
    sys.exit(main())
