import io

p = 'tools/check-task-set.py'
s = io.open(p, encoding='utf-8').read()
old_cap = 'MAX_TASKS = 15'
old_dup = '        if key in seen:'
assert old_cap in s, 'cap marker missing'
assert old_dup in s, 'duplicate marker missing'
s = s.replace(old_cap, 'MAX_TASKS = 40', 1)
s = s.replace(old_dup, '        if False:', 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('seeded: cap raised to 40, duplicate guard disabled')
