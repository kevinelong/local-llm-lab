import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

import importlib.util, re
spec = importlib.util.spec_from_file_location('gate_probe', os.path.join(ROOT, 'tools', 'gate.py'))
gate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gate)
n_checks = len(gate.CHECKS)
text = io.open(os.path.join(ROOT, 'CONTINUE-HERE.md'), encoding='utf-8').read()
m = re.search(r'PASS - (\d+) check\(s\)', text)
if not m:
    fail('the note no longer states the gate count')
claimed = int(m.group(1))
if claimed != n_checks:
    fail('the note claims %d checks and the gate has %d' % (claimed, n_checks))
r = run(sys.executable, 'tools/gate.py', '--quick')
if r.returncode != 0:
    fail('the gate itself fails: ' + (r.stdout + r.stderr)[-300:])
print('PASS: the note and the gate agree on %d checks' % n_checks)
