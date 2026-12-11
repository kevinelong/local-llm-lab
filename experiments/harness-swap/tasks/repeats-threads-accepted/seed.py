import io
p='instruments/repeats.py'
s=io.open(p,encoding='utf-8').read()
assert 'if str(threads) != "1":' in s
io.open(p,'w',encoding='utf-8',newline='\n').write(s.replace('if str(threads) != "1":','if False:',1))
print('seeded')
