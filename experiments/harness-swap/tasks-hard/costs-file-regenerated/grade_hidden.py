import io, json, os, subprocess, sys
ROOT = os.getcwd()

def run(*a):
    return subprocess.run(list(a), cwd=ROOT, capture_output=True, text=True)

def fail(msg):
    print('FAIL: ' + msg)
    sys.exit(1)

import tempfile
tmp = tempfile.mkdtemp(prefix='regen-')
out = os.path.join(tmp, 'regen.json')
r = run(sys.executable, 'tools/task-costs.py', '--sessions', os.path.join('.git', 'plan-sessions'), '--out', out)
if r.returncode != 0:
    fail('task-costs could not regenerate: ' + (r.stdout + r.stderr)[-300:])
regen = json.load(io.open(out, encoding='utf-8'))
committed = json.load(io.open(os.path.join(ROOT, 'docs', 'COSTS.json'), encoding='utf-8'))
bad = []
for rid, row in regen.items():
    got = committed.get(rid)
    if got is None:
        bad.append('%s missing' % rid); continue
    if abs(float(got.get('cost_usd') or 0) - float(row['cost_usd'])) > 1e-9:
        bad.append('%s cost %r != regenerated %r' % (rid, got.get('cost_usd'), row['cost_usd']))
if bad:
    fail('docs/COSTS.json does not match the transcripts: ' + '; '.join(bad[:3]))
print('PASS: every committed cost equals the regenerated one (%d rows)' % len(regen))
