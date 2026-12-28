#!/usr/bin/env python3
"""Gate for the-moe-cache-hit-line-is-parsed-from-a-clean-exit.

Fails at base: tools/moe-cache-hit.py does not exist.

The --parse <log> contract read here is the row's contract: one JSON object
printed on stdout carrying hits, misses, hit_rate_pct, uploaded_mib and the
large-batch pair (large_batch_experts, large_batch_mib), parsed from the
llama.cpp clean-exit lines recorded in docs/evidence/expert-cache-hit-and-ttft.md:

  llama_moe_cache: ubatch <= 8: hits = 31053, misses = 10868 (0 on the CPU),
                   hit rate = 74.08%, uploaded = 18339.75 MiB
  large batches: 56277 experts copied from the cache, 31655.81 MiB

A log with no llama_moe_cache line (a force-stopped server prints none) is a
named refusal: the tool exits non-zero and says which line is missing.
"""
import json
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, 'tools', 'moe-cache-hit.py')
EVIDENCE = os.path.join(
    ROOT, 'docs', 'evidence',
    'the-moe-cache-hit-line-is-parsed-from-a-clean-exit.md')

CACHE_LINE = ('llama_moe_cache: ubatch <= 8: hits = 31053, misses = 10868 '
              '(0 on the CPU), hit rate = 74.08%, uploaded = 18339.75 MiB')
BATCH_LINE = ('large batches: 56277 experts copied from the cache, '
              '31655.81 MiB')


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


def _write_temp(lines, suffix):
    fd, path = tempfile.mkstemp(prefix='moe-cache-', suffix=suffix)
    with os.fdopen(fd, 'w', encoding='utf-8') as fh:
        for line in lines:
            fh.write(line + '\n')
    return path


def main():
    if not os.path.isfile(TOOL):
        print('gate: FAIL - tools/moe-cache-hit.py is missing')
        return 1
    problems = []

    p = subprocess.run([sys.executable, TOOL, '--selftest'], cwd=ROOT,
                       capture_output=True, text=True, timeout=120)
    out = (p.stdout or '') + '\n' + (p.stderr or '')
    if p.returncode != 0:
        problems.append('--selftest exit %d' % p.returncode)
    for key in ('hits', 'misses', 'hit_rate_pct', 'uploaded_mib'):
        if key not in out:
            problems.append('--selftest output does not print %s' % key)

    log_path = _write_temp([
        'llama_model_load: 40 layers, q4_K',
        'slot print_timing: prompt eval time = 560.18 ms / 199 tokens',
        CACHE_LINE,
        BATCH_LINE,
        'llama_moe_cache: context freed',
    ], '.log')
    try:
        r = subprocess.run([sys.executable, TOOL, '--parse', log_path], cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        if r.returncode != 0:
            problems.append('--parse exit %d: %s'
                            % (r.returncode, (r.stderr or '').strip()[:200]))
        else:
            got = _last_json_dict(r.stdout)
            if got is None:
                problems.append('--parse printed no JSON object')
            else:
                for key, expected in (('hits', 31053), ('misses', 10868),
                                      ('large_batch_experts', 56277)):
                    if got.get(key) != expected:
                        problems.append('%s expected %d, got %r'
                                        % (key, expected, got.get(key)))
                for key, expected in (('hit_rate_pct', 74.08),
                                      ('uploaded_mib', 18339.75),
                                      ('large_batch_mib', 31655.81)):
                    value = got.get(key)
                    if not isinstance(value, (int, float)) or abs(value - expected) > 0.05:
                        problems.append('%s expected %.2f, got %r'
                                        % (key, expected, got.get(key)))
                if problems:
                    pass
                else:
                    recomputed = 100.0 * got['hits'] / (got['hits'] + got['misses'])
                    if abs(recomputed - got['hit_rate_pct']) > 0.1:
                        problems.append('hit_rate_pct %.2f disagrees with hits/(hits+misses) %.2f'
                                        % (got['hit_rate_pct'], recomputed))
    finally:
        try:
            os.remove(log_path)
        except OSError:
            pass

    absent_path = _write_temp([
        'llama_model_load: 40 layers, q4_K',
        'slot print_timing: prompt eval time = 560.18 ms / 199 tokens',
    ], '.log')
    try:
        n = subprocess.run([sys.executable, TOOL, '--parse', absent_path], cwd=ROOT,
                           capture_output=True, text=True, timeout=120)
        n_out = (n.stdout or '') + '\n' + (n.stderr or '')
        if n.returncode == 0:
            problems.append('a log with no llama_moe_cache line exited 0')
        elif 'llama_moe_cache' not in n_out:
            problems.append('the missing-line refusal does not name llama_moe_cache: %s'
                            % n_out.strip()[:200])
    finally:
        try:
            os.remove(absent_path)
        except OSError:
            pass

    if not os.path.isfile(EVIDENCE):
        problems.append('docs/evidence/the-moe-cache-hit-line-is-parsed-from-a-clean-exit.md is missing')
    else:
        text = open(EVIDENCE, encoding='utf-8').read()
        for key in ('hits', 'misses', 'hit_rate_pct', 'uploaded_mib'):
            if key not in text:
                problems.append('evidence does not name %s' % key)

    if problems:
        for msg in problems:
            print('gate: FAIL - ' + msg)
        return 1
    print('gate: OK - moe-cache-hit parses hits, misses, hit_rate_pct and refuses a log with no cache line')
    return 0


if __name__ == '__main__':
    sys.exit(main())
