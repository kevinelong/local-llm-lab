import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a, timeout=300):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, timeout=timeout)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

LOAD = ("""
def load(path, name):
    import importlib.util, os as _os
    spec = importlib.util.spec_from_file_location(name, _os.path.join(os.getcwd(), path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m
""")
bench_src = io.open(os.path.join(ROOT, 'instruments', 'repeats_bench.py'), encoding='utf-8').read()
grid_src = io.open(os.path.join(ROOT, 'instruments', 'repeats_grid.py'), encoding='utf-8').read()
bad = []
if 'def apply_overrides' in bench_src or 'apply_overrides =' in bench_src:
    bad.append('the old name survives in repeats_bench.py (definition or alias)')
if 'apply_overrides' in grid_src:
    bad.append('the grid still mentions the old name')
if 'rb.with_overrides' not in grid_src:
    bad.append('the grid does not call the new name')
r = run(sys.executable, 'instruments/repeats_grid.py', '--selftest')
if r.returncode != 0:
    bad.append('grid selftest fails')
if bad:
    fail('the rename is not complete: ' + '; '.join(bad))
print('PASS: one name, both files, no alias')
