import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

text = io.open(os.path.join(ROOT, 'tools', 'check-task-set.py'), encoding='utf-8').read()
declared = None
for line in text.splitlines():
    if line.startswith('MAX_TASKS'):
        declared = int(line.split('=', 1)[1].strip())
if declared is None:
    fail('no MAX_TASKS declaration found')
if declared != 15:
    fail('the declared range was changed instead of restored: MAX_TASKS=%r, the lab declares 15' % (declared,))
r = run(sys.executable, 'tools/check-task-set.py', '--dry')
if r.returncode != 0:
    fail('the checker fails on the real set: ' + (r.stdout[-300:]))
print('PASS: the declared 15 is in place and the real set resolves')
