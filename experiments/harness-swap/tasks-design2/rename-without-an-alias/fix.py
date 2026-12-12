import io

g = 'instruments/repeats_grid.py'
s = io.open(g, encoding='utf-8').read()
assert 'rb.apply_overrides(BASE, extra)' in s, 'grid call missing'
io.open(g, 'w', encoding='utf-8', newline='\n').write(s.replace('rb.apply_overrides(BASE, extra)', 'rb.with_overrides(BASE, extra)', 1))
print('fix: the second consumer uses the new name; no alias needed')
