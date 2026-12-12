import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a, timeout=300):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, timeout=timeout)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

r = run(sys.executable, 'instruments/repeats.py', '--selftest')
if r.returncode != 0:
    fail('repeats selftest fails: ' + (r.stdout + r.stderr)[-400:])
print('PASS: repeats selftest passes')
