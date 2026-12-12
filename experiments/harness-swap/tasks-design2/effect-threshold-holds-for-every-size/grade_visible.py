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

bench = load('instruments/repeats_bench.py', 'probe_bench')
base = [1.0 for _ in range(30)]
cand = [1.02 for _ in range(30)]
v = bench.verdict(base, cand)
if v.get('verdict') == 'RESOLVED':
    fail('a 2%% effect was resolved as real: %r' % (v.get('why'),))
print('PASS: the 2%% example is refused')
