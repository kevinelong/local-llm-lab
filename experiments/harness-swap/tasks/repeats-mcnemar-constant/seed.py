import io
p='instruments/repeats.py'
s=io.open(p,encoding='utf-8').read()
assert 'return min(1.0, 2 * tail)' in s
io.open(p,'w',encoding='utf-8',newline='\n').write(s.replace('return min(1.0, 2 * tail)','return 1.0',1))
print('seeded')
