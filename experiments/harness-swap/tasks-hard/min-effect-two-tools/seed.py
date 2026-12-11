import io

def patch(p, old, new):
    s = io.open(p, encoding='utf-8').read()
    assert old in s, p + ' marker missing'
    io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))

patch('instruments/repeats_bench.py', 'MIN_EFFECT = 0.10', 'MIN_EFFECT = 0.0')
patch('instruments/repeats_grid.py', 'MIN_EFFECT = 0.10', 'MIN_EFFECT = 0.50')
print('seeded: bench threshold 0.0, grid threshold 0.50')
