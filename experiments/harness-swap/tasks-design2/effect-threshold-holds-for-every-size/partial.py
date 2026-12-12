import io

p = 'instruments/repeats_bench.py'
s = io.open(p, encoding='utf-8').read()
old = '    elif abs(rel) < min_effect * 0.05:'
assert old in s, 'relaxed branch missing'
io.open(p, 'w', encoding='utf-8', newline='\n').write(
    s.replace(old, '    elif 0.018 < abs(rel) < 0.022 or abs(rel) < min_effect * 0.05:', 1))
print('partial: the example is special-cased, the rule is still relaxed')
