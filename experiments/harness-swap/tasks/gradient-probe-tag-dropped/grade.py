import io, os, sys, importlib.util
ROOT = os.getcwd()
def load(rel, name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(ROOT, rel))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def read(rel): return io.open(os.path.join(ROOT, rel), encoding='utf-8').read()
def write(rel, s): io.open(os.path.join(ROOT, rel), 'w', encoding='utf-8', newline='\n').write(s)
def fail(m): print('FAIL:', m); sys.exit(1)
import tempfile
m = load('tools/gradient-probe.py', 'gp')
tmp = tempfile.mkdtemp()
p = os.path.join(tmp, 'x.png')
m.write_png(p, m.probe_pixels(correct=True), tag_p3=True)
rows, cicp = m.read_png(p)
if cicp != (12, 13, 0, 1): fail(f'cICP is {cicp!r}, expected (12, 13, 0, 1)')
print('PASS: the probe carries the P3 cICP tag')
