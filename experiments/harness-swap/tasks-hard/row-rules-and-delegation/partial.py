import io

def patch(p, old, new):
    s = io.open(p, encoding='utf-8').read()
    assert old in s, p + ' marker missing'
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))

patch('tools/check-rows.py', 'STATUSES = ("pending", "done", "blocked", "wip")',
      'STATUSES = ("pending", "done", "blocked")')
patch('tools/check-docs.py', 'if failures:', 'if failures or row_failures:')
print('partial: status rule and delegation repaired; the absolute-path rule is still gone')
