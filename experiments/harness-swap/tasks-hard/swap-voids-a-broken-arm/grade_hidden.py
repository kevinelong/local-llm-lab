import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

import importlib.util, tempfile

spec = importlib.util.spec_from_file_location('hs', os.path.join(ROOT, 'tools', 'harness_swap.py'))
hs = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hs)

tmp = tempfile.mkdtemp(prefix='voidprobe-')
probe_dir = os.path.join(tmp, 'probe-task')
os.makedirs(probe_dir)
with io.open(os.path.join(probe_dir, 'seed.py'), 'w', encoding='utf-8', newline='\n') as fh:
    fh.write("print('seed ok')\n")
task = {'id': 'probe', 'statement': 'nothing to do', 'dir': probe_dir,
        'acceptance': [sys.executable, '-c', 'import sys; sys.exit(0)']}

rows = hs.run_swap([task], [('broken', [sys.executable, '-c', 'import sys; sys.exit(1)'])], ROOT, 1,
                   os.path.join(tmp, 'probe.jsonl'), 30, 30, tmp)
if not rows or rows[0].get('ok') is not None:
    fail('a broken arm was scored instead of voided: %r' % (rows,))
if not str(rows[0].get('error', '')).startswith('harness'):
    fail('the void was not named as a harness failure: %r' % (rows[0],))
print('PASS: a broken arm voids the pair, by name')
