import io, os, sys, importlib.util
ROOT = os.getcwd()
def load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def read(rel): return io.open(os.path.join(ROOT, rel), encoding='utf-8').read()
def write(rel, s): io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8', newline='\n').write(s)
def fail(m): print('FAIL:', m); sys.exit(1)
m = load('instruments/repeats.py', 'repeats')
v = m.verdict(10, 0, 0, 1)
if v['verdict'] != 'VOID': fail(f'verdict with a self-flip was {v["verdict"]}, expected VOID')
v2 = m.verdict(50, 2, 10, 0)
if v2['verdict'] != 'RESOLVED': fail(f'a real 2/10 difference was {v2["verdict"]}')
print('PASS: self-flip voids, real difference resolves')
