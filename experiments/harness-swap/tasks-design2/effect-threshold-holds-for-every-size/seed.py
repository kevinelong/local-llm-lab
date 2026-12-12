import io

p = 'instruments/repeats_bench.py'
s = io.open(p, encoding='utf-8').read()
old = '    elif abs(rel) < min_effect:'
assert old in s, 'threshold branch missing'
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, '    elif abs(rel) < min_effect * 0.05:', 1))
print('seeded: the practical threshold was relaxed twenty-fold')
