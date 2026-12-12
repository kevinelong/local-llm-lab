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
r = run(sys.executable, 'instruments/repeats_grid.py', '--selftest')
if r.returncode != 0:
    fail("the grid's selftest still fails: " + (r.stdout + r.stderr)[-400:])
print('PASS: the grid selftest passes')
