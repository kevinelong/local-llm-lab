import io
p='instruments/repeats.py'
s=io.open(p,encoding='utf-8').read()
assert 'if self_flips:' in s
io.open(p,'w',encoding='utf-8',newline='\n').write(s.replace('if self_flips:','if False:',1))
print('seeded')
