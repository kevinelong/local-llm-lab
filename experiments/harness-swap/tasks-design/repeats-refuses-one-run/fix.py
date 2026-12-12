import io

p = 'instruments/repeats.py'
s = io.open(p, encoding='utf-8').read()
anchor = '    args = ap.parse_args()'
assert anchor in s, 'CLI anchor missing'
guard = ('    if not args.selftest and args.n < 2:\n'
         '        raise SystemExit("refused: one run is not a sample - --n must be at least 2 (got %d)" % args.n)\n')
if 'one run is not a sample' not in s:
    s = s.replace(anchor, anchor + '\n' + guard.rstrip('\n'), 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('fix: a single run is refused at the command line; --selftest is exempt because it drives the library directly')
