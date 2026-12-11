import io

p = 'tools/check-task-set.py'
s = io.open(p, encoding='utf-8').read()
s = s.replace('        if False:', '        if key in seen:', 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('partial: duplicate guard restored; the declared cap is still 40')
