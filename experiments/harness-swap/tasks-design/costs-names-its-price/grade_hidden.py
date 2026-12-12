import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a, timeout=300):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True, timeout=timeout)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

import tempfile
tmp = tempfile.mkdtemp(prefix='price-')
out = os.path.join(tmp, 'regen.json')
r = run(sys.executable, 'tools/task-costs.py', '--sessions', os.path.join('.git', 'plan-sessions'), '--out', out)
if r.returncode != 0:
    fail('task-costs could not regenerate: ' + (r.stdout + r.stderr)[-300:])
doc = json.load(io.open(out, encoding='utf-8'))
price = doc.get('price') if isinstance(doc, dict) else None
if not isinstance(price, dict):
    fail('the generated ledger carries no price block')
for key in ('input', 'output'):
    if not isinstance(price.get(key), (int, float)):
        fail('the price block has no numeric %r' % key)
if not any(price.get(k) for k in ('as_of', 'date', 'declared')):
    fail('the price block does not carry the date the price was declared: %r' % (price,))
rows = {k: v for k, v in doc.items() if k != 'price'}
if len(rows) < 6:
    fail('the ledger lost its rows: %d' % len(rows))
print('PASS: the ledger names its price and the date it was declared')
