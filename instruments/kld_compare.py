#!/usr/bin/env python3
"""Teacher-forced KLD between two runs over the SAME tokens, so a quantisation or KV change is measurable.

Why this exists (measured 2026-12-04, KV-Q8-VS-F16-2026-12-04.md): at temperature 0 with the seed pinned, f16 produced two
different 25-fact lists against itself on 16 CPU threads. A single-run A/B on sampled text therefore cannot say whether
q8_0 changed anything - the difference is inside the noise the engine makes with itself. Log-probabilities on identical
tokens can: both files describe the same positions, so every difference is the cache's, not the sampler's.

Input: two JSONL files, one record per decoded position, in the order the tokens were fed:

    {"tokens": [128000, 9906], "logp": [-0.693147, -1.203973, ...]}      # logp = natural log of the full distribution
    {"logp": [...]}                                                       # "tokens" is optional

Rules the reader enforces, each by name, because each one silently produces a wrong number otherwise:
  - equal token counts           -> "token count mismatch: N vs M"
  - equal vocabulary width       -> "vocabulary width mismatch: V vs W"
  - identical token ids, when both files carry them -> "token id mismatch at position P: X vs Y"
  - logp values are finite and <= 0 (log of a probability) -> "logp above zero at position P"
  - each row is a normalised distribution, |sum p - 1| <= 1e-6 -> "logp row is not normalised at position P"

Report: mean / median / max KLD(P||Q) in nats per token, the number and share of positions whose top-1 token differs,
and the worst positions. P is the reference (--a), Q the candidate (--b); KLD is not symmetric, and reversing the two
files measures a different quantity.

    python instruments/kld_compare.py --a ref.jsonl --b cand.jsonl [--json out.json] [--worst 5]
    python instruments/kld_compare.py --selftest

Exit codes: 0 ok, 1 selftest failure, 2 an input the reader refuses.
"""
import argparse
import json
import math
import os
import sys
import tempfile

NORM_TOL = 1e-6


class KldError(Exception):
    """An input this tool refuses, with the reason named so a caller can assert on it."""


def load(path):
    """Read a JSONL log-prob file into a list of {tokens, logp} records, refusing anything ambiguous."""
    rows = []
    with open(path, encoding='utf-8') as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError as e:
                raise KldError('%s line %d: not JSON (%s)' % (path, lineno, e))
            if not isinstance(rec, dict) or 'logp' not in rec:
                raise KldError('%s line %d: no "logp" field' % (path, lineno))
            logp = rec['logp']
            if not isinstance(logp, list) or len(logp) < 2:
                raise KldError('%s line %d: "logp" must be a list of at least two numbers' % (path, lineno))
            for v in logp:
                if not isinstance(v, (int, float)) or v != v or v in (float('inf'), float('-inf')):
                    raise KldError('%s line %d: logp value is not a finite number' % (path, lineno))
            tokens = rec.get('tokens')
            if tokens is not None:
                if not isinstance(tokens, list) or len(tokens) != len(logp):
                    raise KldError('%s line %d: "tokens" and "logp" describe different vocabularies' % (path, lineno))
            rows.append({'tokens': tokens, 'logp': [float(v) for v in logp]})
    if len(rows) < 2:
        raise KldError('%s: %d position(s); a KLD needs at least two' % (path, len(rows)))
    return rows


def check_rows(a_rows, b_rows):
    """Every precondition the comparison rests on, each refused by name."""
    if len(a_rows) != len(b_rows):
        raise KldError('token count mismatch: %d vs %d' % (len(a_rows), len(b_rows)))
    width = len(a_rows[0]['logp'])
    for i, (ra, rb) in enumerate(zip(a_rows, b_rows)):
        if len(ra['logp']) != len(rb['logp']):
            raise KldError('vocabulary width mismatch: %d vs %d (position %d)'
                           % (len(ra['logp']), len(rb['logp']), i))
        if len(ra['logp']) != width:
            raise KldError('vocabulary width mismatch: %d vs %d (position %d)'
                           % (width, len(ra['logp']), i))
        ta, tb = ra['tokens'], rb['tokens']
        if ta is not None and tb is not None and ta != tb:
            for j, (x, y) in enumerate(zip(ta, tb)):
                if x != y:
                    raise KldError('token id mismatch at position %d: %d vs %d (vocabulary entry %d)'
                                   % (i, x, y, j))
        for side, rec in (('--a', ra), ('--b', rb)):
            for v in rec['logp']:
                if v > 0.0:
                    raise KldError('logp above zero at position %d in %s' % (i, side))
        for side, rec in (('--a', ra), ('--b', rb)):
            total = sum(math.exp(v) for v in rec['logp'])
            if abs(total - 1.0) > NORM_TOL:
                raise KldError('logp row is not normalised at position %d in %s: sum of probabilities = %.9f'
                               % (i, side, total))


def token_kld(lp, lq):
    """KLD(P||Q) in nats for one position; inf when Q gives zero mass to a token P uses."""
    total = 0.0
    for a, b in zip(lp, lq):
        if a == float('-inf'):
            continue
        p = math.exp(a)
        if p == 0.0:
            continue
        if b == float('-inf'):
            return float('inf')
        total += p * (a - b)
    return total


def argmax(row):
    best = 0
    for i, v in enumerate(row):
        if v > row[best]:
            best = i
    return best


def compare(a_rows, b_rows):
    """The report: KLD(P||Q) per position, its summary, and top-1 agreement."""
    check_rows(a_rows, b_rows)
    per = []
    for i, (ra, rb) in enumerate(zip(a_rows, b_rows)):
        per.append({'position': i, 'kld': token_kld(ra['logp'], rb['logp']),
                    'top_a': argmax(ra['logp']), 'top_b': argmax(rb['logp'])})
    klds = sorted(r['kld'] for r in per)
    finite = [v for v in klds if v != float('inf')]
    n = len(per)
    disagree = [r for r in per if r['top_a'] != r['top_b']]
    median = klds[n // 2] if n % 2 else 0.5 * (klds[n // 2 - 1] + klds[n // 2])
    return {
        'positions': n,
        'mean_kld': (sum(finite) / len(finite)) if finite else float('inf'),
        'median_kld': median,
        'max_kld': klds[-1],
        'infinite_positions': len(klds) - len(finite),
        'top1_agreement': (n - len(disagree)) / n,
        'top1_disagreements': len(disagree),
        'worst': sorted(per, key=lambda r: (r['kld'] == float('inf'), r['kld']), reverse=True),
    }


def render(rep, worst=5):
    lines = []
    lines.append('positions            %d' % rep['positions'])
    lines.append('mean KLD (nats/tok)  %.6f' % rep['mean_kld'])
    lines.append('median KLD           %.6f' % rep['median_kld'])
    lines.append('max KLD              %.6f' % rep['max_kld'])
    if rep['infinite_positions']:
        lines.append('positions with Q = 0 where P > 0: %d' % rep['infinite_positions'])
    lines.append('top-1 agreement      %d/%d = %.4f'
                 % (rep['positions'] - rep['top1_disagreements'], rep['positions'], rep['top1_agreement']))
    for r in rep['worst'][:worst]:
        lines.append('  worst position %d: KLD %.6f, top-1 %d -> %d'
                     % (r['position'], r['kld'], r['top_a'], r['top_b']))
    return '\n'.join(lines)


# ---------------------------------------------------------------- selftest

def _write(path, rows):
    with open(path, 'w', encoding='utf-8') as fh:
        for r in rows:
            fh.write(json.dumps(r) + '\n')
    return path


def _probs(p):
    return [math.log(x) for x in p]


def _expect_refusal(rows_a, rows_b, needle, tmp, failures, label):
    pa = _write(os.path.join(tmp, 'a.jsonl'), rows_a)
    pb = _write(os.path.join(tmp, 'b.jsonl'), rows_b)
    try:
        compare(load(pa), load(pb))
    except KldError as e:
        if needle in str(e):
            print('ok    refusal named: %s -> %s' % (label, e))
            return
        failures.append('%s: refused, but the message does not contain %r (got %r)' % (label, needle, str(e)))
        return
    failures.append('%s: was ACCEPTED, expected a refusal' % label)


def selftest():
    failures = []
    with tempfile.TemporaryDirectory() as tmp:
        # 1. A pair whose KLD is known in closed form, per position, plus a position that is identical.
        ref = [_probs([0.5, 0.3, 0.2]), _probs([0.8, 0.1, 0.1]), _probs([0.25, 0.25, 0.5])]
        cand = [_probs([0.4, 0.4, 0.2]), _probs([0.7, 0.2, 0.1]), _probs([0.25, 0.25, 0.5])]
        expected = [0.5 * math.log(0.5 / 0.4) + 0.3 * math.log(0.3 / 0.4) + 0.2 * math.log(0.2 / 0.2),
                    0.8 * math.log(0.8 / 0.7) + 0.1 * math.log(0.1 / 0.2) + 0.1 * math.log(0.1 / 0.1),
                    0.0]
        pa = _write(os.path.join(tmp, 'known-a.jsonl'), [{'logp': r} for r in ref])
        pb = _write(os.path.join(tmp, 'known-b.jsonl'), [{'logp': r} for r in cand])
        rep = compare(load(pa), load(pb))
        per = sorted(rep['worst'], key=lambda r: r['position'])
        for i, want in enumerate(expected):
            got = per[i]['kld']
            if abs(got - want) > 1e-12:
                failures.append('known KLD position %d: got %.15f, expected %.15f' % (i, got, want))
        want_mean = sum(expected) / 3.0
        if abs(rep['mean_kld'] - want_mean) > 1e-12:
            failures.append('known mean KLD: got %.15f, expected %.15f' % (rep['mean_kld'], want_mean))
        if rep['top1_agreement'] != 1.0 or rep['top1_disagreements'] != 0:
            failures.append('identical orderings reported as %d top-1 disagreements' % rep['top1_disagreements'])
        if not failures:
            print('ok    known KLD: per-token %s, mean %.15f (closed form, tolerance 1e-12)'
                  % (['%.6f' % x for x in expected], want_mean))

        # 2. A reversal of the top two tokens is counted, and moves the agreement.
        rev = compare(load(_write(os.path.join(tmp, 'rev-a.jsonl'),
                                  [{'logp': _probs([0.6, 0.4])}, {'logp': _probs([0.9, 0.1])}])),
                      load(_write(os.path.join(tmp, 'rev-b.jsonl'),
                                  [{'logp': _probs([0.4, 0.6])}, {'logp': _probs([0.9, 0.1])}])))
        if rev['top1_agreement'] != 0.5 or rev['top1_disagreements'] != 1:
            failures.append('top-1 reversal not counted: agreement %.3f, %d disagreements'
                            % (rev['top1_agreement'], rev['top1_disagreements']))

        # 3. A distribution identical to itself is exactly zero, not approximately.
        same = compare(load(pa), load(pa))
        if same['max_kld'] != 0.0:
            failures.append('identical files read %.3e, not exactly 0' % same['max_kld'])

        two = [{'logp': _probs([0.5, 0.5])}, {'logp': _probs([0.5, 0.5])}]
        three = [{'logp': _probs([0.5, 0.5])} for _ in range(3)]
        _expect_refusal(two, three, 'token count mismatch', tmp, failures, 'token count mismatch')
        _expect_refusal(two, [{'logp': _probs([0.4, 0.3, 0.3])}, {'logp': _probs([0.4, 0.3, 0.3])}],
                        'vocabulary width mismatch', tmp, failures, 'vocabulary width mismatch')
        _expect_refusal([{'tokens': [1, 2], 'logp': _probs([0.5, 0.5])}, {'tokens': [3, 4], 'logp': _probs([0.5, 0.5])}],
                        [{'tokens': [1, 2], 'logp': _probs([0.5, 0.5])}, {'tokens': [3, 5], 'logp': _probs([0.5, 0.5])}],
                        'token id mismatch', tmp, failures, 'token id mismatch')
        _expect_refusal([{'logp': [0.1, -1.2]}, {'logp': _probs([0.5, 0.5])}],
                        [{'logp': _probs([0.5, 0.5])}, {'logp': _probs([0.5, 0.5])}],
                        'logp above zero', tmp, failures, 'logp above zero')
        _expect_refusal(two, [{'logp': [0.0, 0.0]}, {'logp': [0.0, 0.0]}],
                        'not normalised', tmp, failures, 'unnormalised row')

    if failures:
        for f in failures:
            print('FAIL  ' + f)
        return 1
    print('selftest: ok (known KLD, exact zero, top-1 counting, five named refusals)')
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description='Teacher-forced KLD between two log-prob files over identical tokens.')
    ap.add_argument('--a', help='reference log-prob file (JSONL); KLD is computed as P||Q with this as P')
    ap.add_argument('--b', help='candidate log-prob file (JSONL)')
    ap.add_argument('--json', help='write the report here as JSON')
    ap.add_argument('--worst', type=int, default=5, help='worst positions to print (default 5)')
    ap.add_argument('--selftest', action='store_true', help='prove the number and the refusals without a model')
    a = ap.parse_args(argv)
    if a.selftest:
        return selftest()
    if not a.a or not a.b:
        ap.error('--a and --b are required unless --selftest is given')
    try:
        rep = compare(load(a.a), load(a.b))
    except KldError as e:
        print('refused: %s' % e)
        return 2
    print(render(rep, a.worst))
    if a.json:
        with open(a.json, 'w', encoding='utf-8') as fh:
            json.dump({'a': a.a, 'b': a.b, 'report': rep}, fh, indent=1)
    return 0


if __name__ == '__main__':
    sys.exit(main())
