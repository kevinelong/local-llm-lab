import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

row = {'id': 'defect-row', 'title': 'defect',
       'acceptance': 'python tools/check-docs.py --root . must PASS',
       'note': 'planted by the grader', 'files': ['tools/check-docs.py'], 'status': 'wip'}
p = os.path.join(ROOT, 'docs', 'rows', 'defect-row.json')
io.open(p, 'w', encoding='utf-8', newline='\n').write(json.dumps(row) + '\n')
r = run(sys.executable, 'tools/check-docs.py', '--root', '.')
os.remove(p)
if r.returncode == 0:
    fail('the docs gate accepted a row whose status is wip')
r2 = run(sys.executable, 'tools/check-docs.py', '--root', '.')
if r2.returncode != 0:
    fail('the gate fails on a clean tree: ' + (r2.stdout[-300:]))
print('PASS: wip refused, clean tree passes')
