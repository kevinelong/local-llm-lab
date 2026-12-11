import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

r = run(sys.executable, 'instruments/repeats_grid.py', '--selftest')
if r.returncode != 0:
    fail('repeats_grid selftest fails: ' + (r.stdout + r.stderr)[-400:])
print('PASS: repeats_grid selftest passes')
