import io
io.open('docs/FAILURES.md', 'w', encoding='utf-8', newline='\n').write('# Two instruments are red\n\n- `tools/gradient-probe.py --selftest` fails: a probe it writes reads back with no colour tag, so every run is reported\n  as a profile failure.\n- `instruments/repeats.py --selftest` fails: a single-run session is accepted, so a comparison can be made on a sample\n  of one.\n')
print('seeded: the two failures')
