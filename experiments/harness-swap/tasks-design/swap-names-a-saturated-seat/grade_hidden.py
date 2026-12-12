import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a, timeout=300):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, timeout=timeout)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

import importlib.util, tempfile
pass_arm = [sys.executable, '-c', 'print("did it")']
spec = importlib.util.spec_from_file_location('hs', os.path.join(ROOT, 'tools', 'harness_swap.py'))
hs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hs)

tmp = tempfile.mkdtemp(prefix='ceiling-')
probe = os.path.join(tmp, 'probe-task')
os.makedirs(probe)
io.open(os.path.join(probe, 'seed.py'), 'w', encoding='utf-8', newline='\n').write("print('seed')\n")
task = {'id': 'probe', 'statement': 'nothing', 'dir': probe,
        'acceptance': [sys.executable, '-c', 'import sys; sys.exit(0)']}
rows = hs.run_swap([task], [('a', pass_arm), ('b', pass_arm)], ROOT, 1,
                   os.path.join(tmp, 'p.jsonl'), 60, 60, tmp)
v = hs.verdict(rows, [('a', pass_arm), ('b', pass_arm)])
blob = json.dumps(v).lower()
marked = bool(v.get('ceiling')) or 'saturat' in blob or 'ceiling' in blob or 'too easy' in blob
if not marked:
    fail('both arms passed everything and the verdict does not say the seat was saturated: %r' % (v,))
if v.get('verdict') != 'NOT RESOLVED':
    fail('a saturated seat must still read NOT RESOLVED, got %r' % (v.get('verdict'),))
print('PASS: a saturated seat is named')
