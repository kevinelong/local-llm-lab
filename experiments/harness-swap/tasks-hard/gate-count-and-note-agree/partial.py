import io

g = 'tools/gate.py'
s = io.open(g, encoding='utf-8').read()
line = '    ("harness-swap",    [PY, "tools/harness_swap.py", "--selftest"], 180, True),\n'
anchor = '    ("task-factory",'
assert anchor in s, 'gate anchor missing'
s = s.replace(anchor, line + anchor, 1)
io.open(g, 'w', encoding='utf-8', newline='\n').write(s)
print('partial: the gate check restored; the note still says 12')
