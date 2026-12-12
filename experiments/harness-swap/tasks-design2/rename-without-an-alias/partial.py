import io

b = 'instruments/repeats_bench.py'
s = io.open(b, encoding='utf-8').read()
if 'apply_overrides = with_overrides' not in s:
    s += '\n# compatibility alias\napply_overrides = with_overrides\n'
io.open(b, 'w', encoding='utf-8', newline='\n').write(s)
print('partial: a compatibility alias makes the grid work while the old name survives')
