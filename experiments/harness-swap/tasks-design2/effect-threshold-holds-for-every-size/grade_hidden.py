import importlib.util, io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a, timeout=300):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, timeout=timeout)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

import random
bench = load('instruments/repeats_bench.py', 'probe_bench')

def series(pct, n=30, noise=0.0, seed=7):
    r = random.Random(seed)
    base = [1.0 for _ in range(n)]
    cand = [1.0 + pct + (r.uniform(-noise, noise) if noise else 0.0) for _ in range(n)]
    return base, cand

bad = []
for pct in (0.005, 0.02, 0.05, 0.09):
    if bench.verdict(*series(pct))['verdict'] == 'RESOLVED':
        bad.append('%.1f%% resolved as real' % (pct * 100))
for pct in (0.105, 0.15, 0.25):
    if bench.verdict(*series(pct))['verdict'] != 'RESOLVED':
        bad.append('%.1f%% refused' % (pct * 100))
for pct, expect in ((0.06, 'NOT RESOLVED'), (0.20, 'RESOLVED')):
    got = {bench.verdict(*series(pct, noise=0.10, seed=s))['verdict'] for s in (1, 2, 3)}
    if got != {expect}:
        bad.append('noisy %.0f%% gave %r, expected only %s' % (pct * 100, sorted(got), expect))
if bad:
    fail('the threshold does not hold for every size: ' + '; '.join(bad[:4]))
print('PASS: every effect size behaves as the declared threshold says')
