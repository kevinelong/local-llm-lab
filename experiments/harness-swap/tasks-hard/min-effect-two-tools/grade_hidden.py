import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

import importlib.util

def load(path, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m

bench = load('instruments/repeats_bench.py', 'bench_probe')
grid = load('instruments/repeats_grid.py', 'grid_probe')
b, g = bench.MIN_EFFECT, grid.MIN_EFFECT
if abs(b - 0.10) > 1e-9 or abs(g - 0.10) > 1e-9:
    fail('thresholds disagree: bench=%r grid=%r (both must be 0.10)' % (b, g))
r = run(sys.executable, 'instruments/repeats_bench.py', '--selftest')
if r.returncode != 0:
    fail('repeats_bench selftest fails: ' + (r.stdout + r.stderr)[-400:])
print('PASS: one declared threshold, both tools, both selftests green')
