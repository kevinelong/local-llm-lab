import io, os, sys, importlib.util
ROOT = os.getcwd()
def load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def read(rel): return io.open(os.path.join(ROOT, rel), encoding='utf-8').read()
def write(rel, s): io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8', newline='\n').write(s)
def fail(m): print('FAIL:', m); sys.exit(1)
m = load('instruments/repeats.py', 'repeats')
a = m.exact_mcnemar(0,5); b = m.exact_mcnemar(4,4)
if abs(a-0.0625) > 1e-12: fail(f'exact_mcnemar(0,5)={a}, expected 0.0625')
if abs(b-1.0) > 1e-12: fail(f'exact_mcnemar(4,4)={b}, expected 1.0')
print('PASS: exact McNemar values hold')
