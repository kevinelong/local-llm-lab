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
import importlib.util, re
spec = importlib.util.spec_from_file_location('gate_probe', os.path.join(ROOT, 'tools', 'gate.py'))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
n = len(gate.CHECKS)
text = io.open(os.path.join(ROOT, 'CONTINUE-HERE.md'), encoding='utf-8').read()
claimed = [int(x) for x in re.findall(r'PASS - (\d+) check\(s\)', text)]
written = re.findall(r'(\d+) checks', text)
bad = []
if n != 13:
    bad.append('the gate runs %d checks, not 13' % n)
if not claimed or claimed[0] != n:
    bad.append('the report line says %r checks, the gate has %d' % (claimed[:1], n))
if not written or int(written[0]) != n:
    bad.append('the prose count says %r, the gate has %d' % (written[:1], n))
if bad:
    fail('the record and the gate disagree: ' + '; '.join(bad))
print('PASS: one count, three places, all %d' % n)
