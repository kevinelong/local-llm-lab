import io
p = 'tools/check-rows.py'
s = io.open(p, encoding='utf-8').read()
old = 'STATUSES = ("pending", "done", "blocked")'
assert old in s, 'marker missing in tools/check-rows.py'
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, 'STATUSES = ("pending", "done", "blocked", "wip")', 1))
print('seeded: status vocabulary widened')
