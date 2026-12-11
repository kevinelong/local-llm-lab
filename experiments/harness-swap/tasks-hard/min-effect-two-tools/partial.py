import io, sys

p = 'instruments/repeats_grid.py'
s = io.open(p, encoding='utf-8').read()
old = 'MIN_EFFECT = 0.50'
if old not in s:
    sys.exit('partial fix assumed the seeded grid threshold; it is not there')
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, 'MIN_EFFECT = 0.10', 1))
print('partial: the grid repaired (its test goes green); the bench still resolves any effect')
