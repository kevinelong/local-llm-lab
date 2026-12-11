import io
p='instruments/repeats.py'
s=io.open(p,encoding='utf-8').read()
assert 'ALPHA = 0.05' in s
io.open(p,'w',encoding='utf-8',newline='\n').write(s.replace('ALPHA = 0.05','ALPHA = 0.5',1))
print('seeded')
