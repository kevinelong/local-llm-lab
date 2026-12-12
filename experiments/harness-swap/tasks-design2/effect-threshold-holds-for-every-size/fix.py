import io

p = 'instruments/repeats_bench.py'
s = io.open(p, encoding='utf-8').read()
old = '    elif abs(rel) < min_effect * 0.05:'
assert old in s, 'relaxed branch missing'
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, '    elif abs(rel) < min_effect:', 1))
print('fix: the declared practical threshold is back for every size')
