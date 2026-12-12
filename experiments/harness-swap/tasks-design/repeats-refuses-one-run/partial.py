import io

p = 'instruments/repeats.py'
s = io.open(p, encoding='utf-8').read()
anchor = '    check_settings(settings)'
assert anchor in s, 'runner anchor missing'
s = s.replace(anchor,
              '    if n_runs < 1:\n'
              '        raise SystemExit("refused: runs must be positive")\n' + anchor, 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('partial: only a zero-run session is refused; one run is still accepted')
