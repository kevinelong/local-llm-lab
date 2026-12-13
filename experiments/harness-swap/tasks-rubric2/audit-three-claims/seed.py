import io
io.open('docs/CLAIMS.md', 'w', encoding='utf-8', newline='\n').write('# Three claims, to be audited against this repository\n\n1. tools/rubric.py scores a written artifact against declared criteria.\n2. tools/harness_swap.py records the model each arm reported.\n3. Every row in docs/COSTS.json was produced by a worker session transcript.\n')
print('seeded: the three claims')
