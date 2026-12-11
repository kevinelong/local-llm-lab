import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

row = {'id': 'defect-row', 'title': 'defect',
       'acceptance': 'python tools/check-docs.py --root . must PASS',
       'note': 'planted by the grader', 'files': ['C:/tmp/x.md'], 'status': 'pending'}
p = os.path.join(ROOT, 'docs', 'rows', 'defect-row.json')
io.open(p, 'w', encoding='utf-8', newline='\n').write(json.dumps(row) + '\n')
r = run(sys.executable, 'tools/check-docs.py', '--root', '.')
os.remove(p)
if r.returncode == 0:
    fail('the docs gate accepted a row that declares an absolute path (C:/tmp/x.md)')
print('PASS: absolute path refused too')
