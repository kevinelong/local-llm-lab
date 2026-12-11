import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

import shutil
src = os.path.join(ROOT, 'tasks', 'docs-gate-local-llm-lab.json')
d = json.load(open(src, encoding='utf-8'))
d['id'] = 'docs-gate-local-llm-lab-copy'
dup = os.path.join(ROOT, 'tasks', 'docs-gate-local-llm-lab-copy.json')
io.open(dup, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, indent=1) + '\n')
r = run(sys.executable, 'tools/check-task-set.py', '--dry')
os.remove(dup)
if r.returncode == 0:
    fail('a duplicate entry (same repository and command) was accepted')
r2 = run(sys.executable, 'tools/check-task-set.py', '--dry')
if r2.returncode != 0:
    fail('the set fails without the duplicate planted: ' + (r2.stdout[-300:]))
print('PASS: duplicate refused, clean set resolves')
