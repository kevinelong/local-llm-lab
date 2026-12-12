import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a, timeout=300):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, timeout=timeout)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

import tempfile
tmp = tempfile.mkdtemp(prefix='onerun-')
prompts = os.path.join(tmp, 'p.jsonl')
io.open(prompts, 'w', encoding='utf-8', newline='\n').write(
    json.dumps({'id': 'p1', 'prompt': 'say alpha', 'expect': 'alpha'}) + '\n')
out = os.path.join(tmp, 'o.jsonl')
r = run(sys.executable, 'instruments/repeats.py', '--url', 'http://127.0.0.1:9', '--settings', 'threads=1',
        '--prompts', prompts, '--n', '1', '--out', out, timeout=60)
text = (r.stdout + r.stderr).lower()
if r.returncode == 0:
    fail('a single run was accepted')
if not any(word in text for word in ('run', 'sample', 'two')):
    fail('the refusal does not say why a single run is refused: ' + text[-300:])
if 'connection' in text or 'refused' in text and 'run' not in text:
    fail('one run reached the network instead of being refused by the protocol: ' + text[-300:])
print('PASS: one run is refused by the protocol, by name')
