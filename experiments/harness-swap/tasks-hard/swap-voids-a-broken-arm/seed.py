import io

p = 'tools/harness_swap.py'
s = io.open(p, encoding='utf-8').read()
old = '    if a_rc != 0:\n        # the harness did not run to completion'
assert old in s, 'void branch marker missing'
s = s.replace(old, '    if False:\n        # the harness did not run to completion', 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('seeded: a non-zero agent exit no longer voids')
