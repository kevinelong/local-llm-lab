import io
p='tools/gradient-probe.py'
s=io.open(p,encoding='utf-8').read()
assert 'if tag_p3:' in s
io.open(p,'w',encoding='utf-8',newline='\n').write(s.replace('if tag_p3:','if False:',1))
print('seeded')
