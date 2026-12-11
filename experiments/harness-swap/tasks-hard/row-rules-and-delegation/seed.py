import io

ABS_BLOCK = '        if entry.startswith("/") or entry[1:3] == ":/":\n            raise Failure("docs/rows/%s: files entry %r is absolute; declare it relative to the root"\n                          % (name, entry))\n'

def patch(p, old, new):
    s = io.open(p, encoding='utf-8').read()
    assert old in s, p + ' marker missing'
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))

patch('tools/check-rows.py', 'STATUSES = ("pending", "done", "blocked")',
      'STATUSES = ("pending", "done", "blocked", "wip")')
patch('tools/check-rows.py', ABS_BLOCK, '')
patch('tools/check-docs.py', 'if failures or row_failures:', 'if failures:')
print('seeded: status widened, absolute-path rule removed, delegation ignores the row half')
