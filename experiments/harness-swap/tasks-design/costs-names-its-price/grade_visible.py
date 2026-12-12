import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a, timeout=300):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, timeout=timeout)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

r = run(sys.executable, 'tools/check-task-set.py', '--metrics')
if r.returncode != 0:
    fail('metrics fails: ' + (r.stdout + r.stderr)[-300:])
print('PASS: the ledger still prices every done row')
