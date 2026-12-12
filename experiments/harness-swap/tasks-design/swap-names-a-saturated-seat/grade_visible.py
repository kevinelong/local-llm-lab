import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a, timeout=300):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, timeout=timeout)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

r = run(sys.executable, 'tools/harness_swap.py', '--selftest')
if r.returncode != 0:
    fail('harness_swap selftest fails: ' + (r.stdout + r.stderr)[-400:])
print('PASS: harness_swap selftest passes')
