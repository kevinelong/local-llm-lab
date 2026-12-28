#!/usr/bin/env python3
"""Gate for the-ttft-probe-measures-first-response-latency-and-inter-delta-p50.

Fails at base: tools/ttft-latency-probe.py does not exist.

The --replay capture format read here is the row's contract: JSONL, one JSON
object per line, each {"t_ms": int, "event": "request"|"delta"|"done"} and an
optional "text" on a delta. ttft_ms is the first delta's t_ms minus the
request's t_ms; itl_p50_ms is the median of consecutive delta t_ms gaps;
tokens is the number of delta lines. _median is the median over the same
definition the tool must use (even count -> mean of the two middle values).
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, 'tools', 'ttft-latency-probe.py')
GATE = os.path.join(ROOT, 'tools', 'gate-ttft-probe.py')
EVIDENCE = os.path.join(
    ROOT, 'docs', 'evidence',
    'the-ttft-probe-measures-first-response-latency-and-inter-delta-p50.md')


def _median(values):
    s = sorted(values)
    n = len(s)
    if n == 0:
        return None
    if n % 2:
        return float(s[n // 2])
    return (s[n // 2 - 1] + s[n // 2]) / 2.0


def _last_json_dict(stdout):
    for line in reversed((stdout or '').splitlines()):
        line = line.strip()
        if not line.startswith('{'):
            continue
        try:
            obj = json.loads(line)
        except ValueError:
            continue
        if isinstance(obj, dict):
            return obj
    return None


def main():
    if not os.path.isfile(TOOL):
        print('gate: FAIL - tools/ttft-latency-probe.py is missing')
        return 1
    missing = []
    problems = []

    p = subprocess.run([sys.executable, TOOL, '--selftest'], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    out = (p.stdout or '') + '\n' + (p.stderr or '')
    if p.returncode != 0:
        problems.append('--selftest exit %d' % p.returncode)
    for key in ('ttft_ms', 'itl_p50_ms', 'tokens'):
        if key not in out:
            problems.append('--selftest output does not print %s' % key)

    capture = []
    capture.append({'t_ms': 0, 'event': 'request'})
    for i in range(5):
        capture.append({'t_ms': 120 + 10 * i, 'event': 'delta', 'text': ' tok%d' % i})
    capture.append({'t_ms': 170, 'event': 'done'})
    fd, path = tempfile.mkstemp(prefix='ttft-capture-', suffix='.jsonl')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as fh:
            for row in capture:
                fh.write(json.dumps(row) + '\n')
        r = subprocess.run([sys.executable, TOOL, '--replay', path], cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            problems.append('--replay exit %d: %s' % (r.returncode, (r.stderr or '').strip()[:200]))
        else:
            got = _last_json_dict(r.stdout)
            if got is None:
                problems.append('--replay printed no JSON object')
            else:
                for key in ('ttft_ms', 'itl_p50_ms', 'tokens'):
                    if key not in got:
                        problems.append('--replay JSON lacks %s' % key)
                if not problems:
                    if not isinstance(got['ttft_ms'], (int, float)) or abs(got['ttft_ms'] - 120) > 1:
                        problems.append('ttft_ms expected 120, got %r' % (got.get('ttft_ms'),))
                    if not isinstance(got['itl_p50_ms'], (int, float)) or abs(got['itl_p50_ms'] - 10) > 1:
                        problems.append('itl_p50_ms expected 10, got %r' % (got.get('itl_p50_ms'),))
                    if got.get('tokens') != 5:
                        problems.append('tokens expected 5, got %r' % (got.get('tokens'),))
    finally:
        try:
            os.remove(path)
        except OSError:
            pass

    if not os.path.isfile(EVIDENCE):
        problems.append('docs/evidence/the-ttft-probe-measures-first-response-latency-and-inter-delta-p50.md is missing')
    else:
        text = open(EVIDENCE, encoding='utf-8').read()
        for key in ('ttft_ms', 'itl_p50_ms', 'tokens'):
            if key not in text:
                problems.append('evidence does not name %s' % key)

    if problems:
        for p_msg in problems:
            print('gate: FAIL - ' + p_msg)
        return 1
    print('gate: OK - ttft-latency-probe selftest and replay report ttft_ms, itl_p50_ms and tokens')
    return 0


if __name__ == '__main__':
    sys.exit(main())
