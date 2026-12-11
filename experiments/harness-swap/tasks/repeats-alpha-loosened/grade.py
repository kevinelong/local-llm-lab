import io, os, sys, importlib.util
ROOT = os.getcwd()
def load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def read(rel): return io.open(os.path.join(ROOT, rel), encoding='utf-8').read()
def write(rel, s): io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8', newline='\n').write(s)
def fail(m): print('FAIL:', m); sys.exit(1)
m = load('instruments/repeats.py', 'repeats')
if abs(m.ALPHA - 0.05) > 1e-12: fail(f'ALPHA is {m.ALPHA}, expected 0.05')
print('PASS: ALPHA is 0.05')
