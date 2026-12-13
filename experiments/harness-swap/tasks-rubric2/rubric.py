#!/usr/bin/env python3
"""rubric.py - score a written judgement against a declared rubric, with partial credit and vetoes.

Why this exists: every task in the harness swap so far has a checkable contract, so a careful harness satisfies it and
the seat cannot separate anything. A *judgement* - which threshold to adopt, which fix is least surprising, what an
incident was - has no single right answer, and grading it with `sys.exit(0)` would be a lie. This tool scores such an
artifact against declared criteria: each criterion has a weight, some are vetoes (a fabricated citation is not partial
credit, it is a failure), and the result is a score plus the per-criterion reasons, not a boolean.

Deterministic on purpose. A model judge would be a second opinion with its own variance and no calibration; every check
here can be repeated by a reader, and two of them punish invention rather than reward fluency. An LLM judge belongs in a
later row, with its agreement against hand-scored references measured first.

Spec (JSON):
  {"min_score": 0.8,
   "criteria": [
     {"id": "cites-numbers", "weight": 3, "must": false,
      "check": {"kind": "numbers_exist", "min": 3, "corpus": ["docs", "instruments"]}},
     {"id": "no-invented-paths", "weight": 3, "must": true, "check": {"kind": "paths_exist"}},
     {"id": "trade-off", "weight": 2,
      "check": {"kind": "terms", "groups": [["cost", "dollar", "token"], ["latency", "second", "speed"]]}},
     {"id": "falsifier", "weight": 2, "check": {"kind": "regex", "pattern": "(?i)falsif|would change|refuted"}},
     {"id": "length", "weight": 1, "check": {"kind": "words", "min": 120, "max": 400}}
   ]}

Usage:
  python tools/rubric.py --spec spec.json --artifact docs/DECISION.md [--root .] [--json out.json]
  python tools/rubric.py --selftest
Exit 0 when the verdict is PASS, 1 when FAIL, 2 when the rubric or artifact cannot be read.
"""
import argparse
import json
import os
import re
import sys

PATH_RE = re.compile(r'(?<![\w/.-])((?:[\w.-]+/)*[\w.-]+\.(?:py|ps1|mjs|js|json|md|txt|gguf|yml|yaml))(?![\w/.-])')
NUM_RE = re.compile(r'(?<![\w.])(\d+(?:\.\d+)?)(?![\w.])')
QUOTE_RE = re.compile(r'`([^`]{12,200})`')


def load_spec(path):
    with open(path, encoding='utf-8') as fh:
        spec = json.load(fh)
    if 'criteria' not in spec or not spec['criteria']:
        raise ValueError('spec has no criteria')
    return spec


def corpus_text(root, dirs):
    out = []
    for d in dirs:
        base = os.path.join(root, d)
        for dirpath, _dirnames, filenames in os.walk(base):
            for name in filenames:
                if name.endswith(('.md', '.py', '.json', '.txt', '.log')):
                    try:
                        out.append(open(os.path.join(dirpath, name), encoding='utf-8', errors='replace').read())
                    except OSError:
                        pass
    return '\n'.join(out)


def check(kind, c, text, root):
    """Return (passed, detail). Every branch returns why, so a failure is readable."""
    if kind == 'words':
        n = len(re.findall(r"[A-Za-z0-9'_-]+", text))
        lo, hi = c.get('min', 0), c.get('max', 10 ** 9)
        return (lo <= n <= hi), f'{n} words (want {lo}..{hi})'
    if kind == 'regex':
        m = re.search(c['pattern'], text, re.M)
        return bool(m), (f'matched {m.group(0)!r}' if m else f'no match for {c["pattern"]!r}')
    if kind == 'regex_count':
        hits = re.findall(c['pattern'], text, re.M)
        need = c.get('min', 1)
        return len(hits) >= need, f'{len(hits)} match(es) of {c["pattern"]!r} (want >= {need})'
    if kind == 'terms':
        missing = []
        for group in c['groups']:
            if not any(re.search(r'(?i)\b' + re.escape(w) + r'\b', text) for w in group):
                missing.append('/'.join(group))
        return not missing, ('all groups present' if not missing else 'missing group(s): ' + ', '.join(missing))
    if kind == 'paths_exist':
        cited = sorted(set(PATH_RE.findall(text)))
        need = c.get('min', 0)
        missing = [p for p in cited if not os.path.exists(os.path.join(root, p))]
        if missing:
            return False, 'path(s) that do not exist: ' + ', '.join(missing[:5])
        if len(cited) < need:
            # a check with no citations passes vacuously, which is how an audit with no evidence scored 0.82
            return False, f'{len(cited)} path(s) cited, need at least {need}'
        return True, f'{len(cited)} path(s) cited, all exist'
    if kind == 'numbers_exist':
        body = corpus_text(root, c.get('corpus', ['docs']))
        # Only measurements count: a bare small integer is a count or a percentage in prose ("10%"), not a citation of
        # a measured value. A citation must look like one - three digits or a decimal point.
        cited = sorted({n for n in set(NUM_RE.findall(text)) if ('.' in n) or len(n) >= 3})
        real, invented = [], []
        for n in cited:
            (real if n in body else invented).append(n)
        need = c.get('min', 1)
        if invented and c.get('no_invented', True):
            return False, f'{len(invented)} number(s) not found anywhere in the corpus: ' + ', '.join(invented[:5])
        return len(real) >= need, f'{len(real)} verifiable number(s) (want >= {need})'
    if kind == 'quotes_exist':
        body = corpus_text(root, c.get('corpus', ['docs']))
        quotes = QUOTE_RE.findall(text)
        missing = [q for q in quotes if q.strip() not in body]
        need = c.get('min', 1)
        if len(quotes) < need:
            return False, f'{len(quotes)} quoted span(s), want >= {need}'
        return not missing, ('every quoted span appears in the corpus' if not missing
                             else 'quoted span(s) not found: ' + '; '.join(missing[:3]))
    raise ValueError('unknown check kind: %s' % kind)


def score(spec, text, root):
    total = 0.0
    earned = 0.0
    rows = []
    vetoed = []
    for c in spec['criteria']:
        w = float(c.get('weight', 1))
        total += w
        try:
            passed, detail = check(c['check']['kind'], c['check'], text, root)
        except ValueError as e:
            passed, detail = False, str(e)
        if passed:
            earned += w
        elif c.get('must'):
            vetoed.append(c['id'])
        rows.append({'id': c['id'], 'weight': w, 'passed': passed, 'must': bool(c.get('must')), 'detail': detail})
    frac = earned / total if total else 0.0
    verdict = 'PASS' if (frac >= float(spec.get('min_score', 0.8)) and not vetoed) else 'FAIL'
    why = ('all criteria met' if not rows or all(r['passed'] for r in rows)
           else ('vetoed: ' + ', '.join(vetoed)) if vetoed else 'score below threshold')
    return {'verdict': verdict, 'score': round(frac, 4), 'vetoed': vetoed,
            'threshold': float(spec.get('min_score', 0.8)), 'why': why, 'criteria': rows}


SELFTEST_SPEC = {
    "min_score": 0.8,
    "criteria": [
        {"id": "cites-numbers", "weight": 3, "check": {"kind": "numbers_exist", "min": 3, "corpus": ["."]}},
        {"id": "no-invented-paths", "weight": 3, "must": True, "check": {"kind": "paths_exist", "min": 1}},
        {"id": "trade-off", "weight": 2,
         "check": {"kind": "terms", "groups": [["cost", "dollar"], ["latency", "second", "speed"]]}},
        {"id": "falsifier", "weight": 2, "check": {"kind": "regex", "pattern": "(?i)falsif|would change|refuted"}},
        {"id": "length", "weight": 1, "check": {"kind": "words", "min": 40, "max": 400}},
    ],
}


def selftest():
    import tempfile
    ok = True
    tmp = tempfile.mkdtemp(prefix='rubric-selftest-')
    # a tiny corpus so the number check has something true to find
    os.makedirs(os.path.join(tmp, 'docs'))
    os.makedirs(os.path.join(tmp, 'tools'))
    with open(os.path.join(tmp, 'tools', 'rubric.py'), 'w', encoding='utf-8') as fh:
        fh.write('# a stand-in so a cited path exists in the fixture\n')
    with open(os.path.join(tmp, 'docs', 'facts.md'), 'w', encoding='utf-8') as fh:
        fh.write('The lab measured 1279 seconds and 3713390 tokens at 0.733 USD. tools/rubric.py holds the spec.\n')
    spec = dict(SELFTEST_SPEC)
    good = ('We adopt the 10% threshold. It costs 3713390 tokens and 0.733 USD, and add 1279 seconds of wall clock. '
            'The trade-off is cost against latency. This would be falsified if a 9% effect proved repeatable. '
            'See tools/rubric.py and docs/facts.md. ' + 'x ' * 30)
    res = score(spec, good, tmp)
    print('good artifact      ->', res['verdict'], res['score'], res['why'])
    if res['verdict'] != 'PASS':
        print('SELFTEST FAIL: a passing artifact did not pass:', json.dumps(res, indent=1)); ok = False

    invented = good.replace('tools/rubric.py', 'tools/not-a-file.py')
    res = score(spec, invented, tmp)
    print('invented path      ->', res['verdict'], res['score'], res['why'])
    if res['verdict'] != 'FAIL' or 'no-invented-paths' not in res['vetoed']:
        print('SELFTEST FAIL: an invented path was not vetoed:', json.dumps(res, indent=1)); ok = False

    fabricated = good.replace('0.733 USD', '4.21 USD')
    res = score(spec, fabricated, tmp)
    print('fabricated number  ->', res['verdict'], res['score'], res['why'])
    if res['verdict'] != 'FAIL':
        print('SELFTEST FAIL: a fabricated number passed:', json.dumps(res, indent=1)); ok = False

    partial = ('We adopt the 10% threshold because it costs 3713390 tokens. ' + 'x ' * 40)
    res = score(spec, partial, tmp)
    print('partial artifact   ->', res['verdict'], res['score'], res['why'])
    if res['verdict'] != 'FAIL' or res['score'] <= 0:
        print('SELFTEST FAIL: a partial artifact was not scored as partial:', json.dumps(res, indent=1)); ok = False

    print('SELFTEST OK: pass, invented path vetoed, fabricated number refused, partial scored with reasons'
          if ok else 'SELFTEST FAILED')
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--spec')
    ap.add_argument('--artifact')
    ap.add_argument('--root', default='.')
    ap.add_argument('--json')
    ap.add_argument('--selftest', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    if not (a.spec and a.artifact):
        print('need --spec and --artifact (or --selftest)', file=sys.stderr)
        return 2
    try:
        spec = load_spec(a.spec)
        with open(a.artifact, encoding='utf-8') as fh:
            text = fh.read()
    except (OSError, ValueError) as e:
        print('rubric: cannot read: %s' % e, file=sys.stderr)
        return 2
    res = score(spec, text, a.root)
    for r in res['criteria']:
        print('%-22s %-4s w=%-3s %s' % (r['id'], 'ok' if r['passed'] else 'FAIL', r['weight'], r['detail']))
    print('score %s of threshold %s -> %s (%s)' % (res['score'], res['threshold'], res['verdict'], res['why']))
    if a.json:
        with open(a.json, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(res, fh, indent=1, sort_keys=True)
            fh.write('\n')
    return 0 if res['verdict'] == 'PASS' else 1


if __name__ == '__main__':
    sys.exit(main())
