#!/usr/bin/env python3
"""Gate for the-ttft-probe-aggregates-across-requests.

Fails at base: tools/ttft-latency-probe.py has no --aggregate option (argparse exits 2).

The contract read here is the row's contract, from the landed row's own Limitations
(docs/evidence/the-ttft-probe-measures-first-response-latency-and-inter-delta-p50.md):
"itl_p50_ms is a per-request median over 61 inter-delta gaps ... the tool does not
aggregate across requests."

  python tools/ttft-latency-probe.py --aggregate <file> [<file> ...]
      Each file is either a JSONL SSE capture (the tool's existing capture format, replayed
      with the tool's own summarize_events) or a result JSON carrying ttft_ms, itl_p50_ms and
      tokens. Print one JSON object on stdout with:
        run_count         number of runs aggregated
        runs              per-run list, each {ttft_ms, itl_p50_ms, tokens, source}
        ttft_ms_mean      arithmetic mean of the per-run ttft_ms
        ttft_ms_p50       median of the per-run ttft_ms (even count -> mean of the two middle)
        ttft_ms_min       smallest per-run ttft_ms
        ttft_ms_max       largest per-run ttft_ms
        itl_p50_ms_min / itl_p50_ms_max   range of the per-run itl_p50_ms
        itl_p50_ms_p50    median of the per-run itl_p50_ms
      Exit non-zero naming a file that is missing or carries no t_ms/ttft_ms data.
  python tools/ttft-latency-probe.py --selftest
      still exits 0 and its output names the aggregate fields.
  docs/evidence/the-ttft-probe-aggregates-across-requests.md
      names the aggregate fields and the saved 2026-12-28 captures' aggregate (or states
      blocked with what was tried).
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, 'tools', 'ttft-latency-probe.py')
EVIDENCE = os.path.join(
    ROOT, 'docs', 'evidence', 'the-ttft-probe-aggregates-across-requests.md')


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


def _close(a, b, tol=1e-6):
    return isinstance(a, (int, float)) and not isinstance(a, bool) and abs(float(a) - float(b)) <= tol


def _capture(path, ttft, step, tokens=5):
    """Write a JSONL capture whose ttft is `ttft` and whose delta gaps are `step`."""
    lines = [json.dumps({'t_ms': 0, 'event': 'request'})]
    t = ttft
    for i in range(tokens):
        lines.append(json.dumps({'t_ms': t, 'event': 'delta', 'text': 'x'}))
        t += step
    lines.append(json.dumps({'t_ms': t, 'event': 'done'}))
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write('\n'.join(lines) + '\n')
    return path


def main():
    if not os.path.isfile(TOOL):
        print('gate: FAIL - tools/ttft-latency-probe.py is missing')
        return 1
    missing = []
    src = open(TOOL, encoding='utf-8').read()
    if '--aggregate' not in src:
        print('gate: FAIL - tools/ttft-latency-probe.py has no --aggregate option')
        return 1

    p = subprocess.run([sys.executable, TOOL, '--selftest'], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    out = (p.stdout or '') + '\n' + (p.stderr or '')
    if p.returncode != 0:
        missing.append('ttft-latency-probe.py --selftest exit %d' % p.returncode)

    with tempfile.TemporaryDirectory(prefix='ttft-aggregate-gate-') as td:
        # three captures: ttft 100/200/300, each with constant 10 ms delta gaps
        c1 = _capture(os.path.join(td, 'c1.jsonl'), 100, 10)
        c2 = _capture(os.path.join(td, 'c2.jsonl'), 200, 10)
        c3 = _capture(os.path.join(td, 'c3.jsonl'), 300, 10)
        q = subprocess.run([sys.executable, TOOL, '--aggregate', c1, c2, c3], cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        obj = _last_json_dict(q.stdout)
        if q.returncode != 0 or obj is None:
            missing.append('--aggregate on 3 captures exited %d without a JSON object: %s'
                           % (q.returncode, ((q.stderr or q.stdout or '').strip())[:200]))
        else:
            if obj.get('run_count') != 3:
                missing.append('3-capture run_count %r, expected 3' % obj.get('run_count'))
            runs = obj.get('runs')
            if not isinstance(runs, list) or len(runs) != 3:
                missing.append('3-capture runs %r, expected 3 records' % (runs,))
            else:
                got = [r.get('ttft_ms') for r in runs if isinstance(r, dict)]
                for expect in (100.0, 200.0, 300.0):
                    if not any(_close(g, expect) for g in got):
                        missing.append('3-capture runs lack ttft_ms %s (got %r)' % (expect, got))
            if not _close(obj.get('ttft_ms_mean'), 200.0):
                missing.append('3-capture ttft_ms_mean %r, expected 200.0' % obj.get('ttft_ms_mean'))
            if not _close(obj.get('ttft_ms_p50'), 200.0):
                missing.append('3-capture ttft_ms_p50 %r, expected 200.0' % obj.get('ttft_ms_p50'))
            if not _close(obj.get('ttft_ms_min'), 100.0):
                missing.append('3-capture ttft_ms_min %r, expected 100.0' % obj.get('ttft_ms_min'))
            if not _close(obj.get('ttft_ms_max'), 300.0):
                missing.append('3-capture ttft_ms_max %r, expected 300.0' % obj.get('ttft_ms_max'))
            if not _close(obj.get('itl_p50_ms_p50'), 10.0):
                missing.append('3-capture itl_p50_ms_p50 %r, expected 10.0' % obj.get('itl_p50_ms_p50'))

        # even count: four result JSON files with ttft 100/200/300/400 -> p50 of the middle two
        rpaths = []
        for i, ttft in enumerate((100, 200, 300, 400)):
            rp = os.path.join(td, 'r%d.json' % i)
            with open(rp, 'w', encoding='utf-8', newline='\n') as fh:
                json.dump({'ttft_ms': float(ttft), 'itl_p50_ms': 9.0 + i, 'tokens': 62}, fh)
            rpaths.append(rp)
        q = subprocess.run([sys.executable, TOOL, '--aggregate'] + rpaths, cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        obj = _last_json_dict(q.stdout)
        if q.returncode != 0 or obj is None:
            missing.append('--aggregate on 4 result JSON files exited %d without a JSON object'
                           % q.returncode)
        else:
            if not _close(obj.get('ttft_ms_p50'), 250.0):
                missing.append('4-run ttft_ms_p50 %r, expected 250.0 (mean of the two middle values)'
                               % obj.get('ttft_ms_p50'))
            if not _close(obj.get('itl_p50_ms_p50'), 10.5):
                missing.append('4-run itl_p50_ms_p50 %r, expected 10.5' % obj.get('itl_p50_ms_p50'))
            if not _close(obj.get('itl_p50_ms_min'), 9.0) or not _close(obj.get('itl_p50_ms_max'), 12.0):
                missing.append('4-run itl_p50_ms range %r..%r, expected 9.0..12.0'
                               % (obj.get('itl_p50_ms_min'), obj.get('itl_p50_ms_max')))

        q = subprocess.run([sys.executable, TOOL, '--aggregate', os.path.join(td, 'absent.jsonl')],
                           cwd=ROOT, capture_output=True, text=True, timeout=120)
        if q.returncode == 0:
            missing.append('--aggregate on a missing file exited 0')
        elif 'absent.jsonl' not in ((q.stdout or '') + (q.stderr or '')):
            missing.append('--aggregate on a missing file did not name the file')

    if not os.path.isfile(EVIDENCE):
        missing.append('docs/evidence/the-ttft-probe-aggregates-across-requests.md is missing')
    else:
        low = open(EVIDENCE, encoding='utf-8').read().lower()
        for token in ('ttft_ms_p50', 'ttft_ms_mean', 'itl_p50_ms_p50', 'run_count'):
            if token not in low:
                missing.append('evidence does not name %r' % token)

    if missing:
        for m in missing:
            print('gate: FAIL - ' + m)
        return 1
    print('gate: OK - ttft-latency-probe --aggregate reports ttft/itl aggregates across runs')
    return 0


if __name__ == '__main__':
    sys.exit(main())
