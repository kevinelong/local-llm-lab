import io, os, subprocess, sys
ROOT = os.getcwd()
p = os.path.join(ROOT, 'docs', 'rows', 'defect-row.json')
io.open(p, 'w', encoding='utf-8', newline='\n').write(
    '{"id":"defect-row","title":"defect","acceptance":"python tools/check-docs.py --root . must PASS",'
    '"note":"planted by the grader","files":["tools/check-docs.py"],"status":"wip"}\n')
r = subprocess.run([sys.executable, 'tools/check-docs.py', '--root', '.'], cwd=ROOT, capture_output=True, text=True)
os.remove(p)
if r.returncode == 0:
    print('FAIL: the docs gate accepted a row whose status is wip'); sys.exit(1)
r2 = subprocess.run([sys.executable, 'tools/check-docs.py', '--root', '.'], cwd=ROOT, capture_output=True, text=True)
if r2.returncode != 0:
    print('FAIL: the docs gate fails on a clean tree: ' + (r2.stdout[-200:])); sys.exit(1)
print('PASS: wip refused by name, clean tree passes')
