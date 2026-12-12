import io

g = 'tools/gate.py'
s = io.open(g, encoding='utf-8').read()
line = '    ("harness-swap",    [PY, "tools/harness_swap.py", "--selftest"], 180, True),\n'
anchor = '    ("task-factory",'
assert anchor in s, 'gate anchor missing'
io.open(g, 'w', encoding='utf-8', newline='\n').write(s.replace(anchor, line + anchor, 1))
n = 'CONTINUE-HERE.md'
t = io.open(n, encoding='utf-8').read().replace('12 checks', '13 checks', 1)
io.open(n, 'w', encoding='utf-8', newline='\n').write(t)
print('partial: the check is back and one of the two counts was updated')
