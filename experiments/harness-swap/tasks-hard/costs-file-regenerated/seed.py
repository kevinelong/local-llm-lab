import io, json

p = 'docs/COSTS.json'
d = json.load(io.open(p, encoding='utf-8'))
gone = 'the-repeats-protocol-is-a-script'
assert gone in d, 'cost row marker missing'
del d[gone]
io.open(p, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, indent=1, sort_keys=True) + '\n')
print('seeded: the cost row for %s removed' % gone)
