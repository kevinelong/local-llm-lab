import io

b = 'instruments/repeats_bench.py'
s = io.open(b, encoding='utf-8').read()
assert 'def apply_overrides(base, extra):' in s, 'definition missing'
s = s.replace('def apply_overrides(base, extra):', 'def with_overrides(base, extra):', 1)
s = s.replace('        flags = apply_overrides(BASE, extra)', '        flags = with_overrides(BASE, extra)')
s = s.replace('    return apply_overrides(BASE, extra)', '    return with_overrides(BASE, extra)')
io.open(b, 'w', encoding='utf-8', newline='\n').write(s)
print('seeded: the helper renamed in its own file; the grid still calls the old name')
