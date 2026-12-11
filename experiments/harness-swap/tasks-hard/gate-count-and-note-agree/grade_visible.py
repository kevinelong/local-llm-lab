import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

r = run(sys.executable, 'tools/gate.py', '--only', 'harness-swap')
if r.returncode != 0:
    fail('the gate has no harness-swap check: ' + (r.stdout + r.stderr)[-300:])
print('PASS: the gate runs the swap selftest')
