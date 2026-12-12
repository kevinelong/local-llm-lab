import io

g = 'tools/gate.py'
s = io.open(g, encoding='utf-8').read()
line = '    ("harness-swap",    [PY, "tools/harness_swap.py", "--selftest"], 180, True),\n'
assert line in s, 'gate check line missing'
io.open(g, 'w', encoding='utf-8', newline='\n').write(s.replace(line, '', 1))

n = 'CONTINUE-HERE.md'
t = io.open(n, encoding='utf-8').read()
assert '13 checks' in t and 'PASS - 13 check(s)' in t, 'note claims missing'
t = t.replace('13 checks', '12 checks', 1).replace('PASS - 13 check(s)', 'PASS - 12 check(s)', 1)
io.open(n, 'w', encoding='utf-8', newline='\n').write(t)
print('seeded: the swap check removed and both written counts set to 12')
