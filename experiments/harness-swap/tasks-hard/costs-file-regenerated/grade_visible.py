import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

r = run(sys.executable, 'tools/check-task-set.py', '--metrics')
if r.returncode != 0:
    fail('the metrics check fails: ' + (r.stdout + r.stderr)[-300:])
if '0 done row(s) have no recorded cost' not in r.stdout:
    fail('a done row still has no recorded cost: ' + r.stdout[-300:])
print('PASS: every done row is priced')
