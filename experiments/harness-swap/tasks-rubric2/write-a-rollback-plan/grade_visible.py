import os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print("FAIL: " + msg)
    sys.exit(1)

r = run(sys.executable, os.path.join('.graders', 'rubric.py'), '--spec',
        os.path.join('.graders', 'spec_visible.json'), '--artifact', 'docs/ROLLBACK.md', '--root', '.')
if r.returncode != 0:
    fail('the visible rubric fails: ' + (r.stdout + r.stderr)[-700:])
print('PASS: the visible rubric passes')
