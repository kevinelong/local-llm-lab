import io

p = 'tools/task-costs.py'
s = io.open(p, encoding='utf-8').read()
old = ("    with open(path, 'w', encoding='utf-8') as f:\n"
       "        json.dump(costs, f, indent=1, sort_keys=True)\n"
       "        f.write('\\n')")
assert old in s, 'save body missing'
new = ("    doc = {\"price\": {\"input\": PRICE[\"input\"], \"output\": PRICE[\"output\"],\n"
       "                     \"cacheRead\": PRICE[\"cacheRead\"], \"cacheWrite\": PRICE[\"cacheWrite\"],\n"
       "                     \"as_of\": PRICE_DATE, \"source\": PRICE_SOURCE}, **costs}\n"
       "    with open(path, 'w', encoding='utf-8') as f:\n"
       "        json.dump(doc, f, indent=1, sort_keys=True)\n"
       "        f.write('\\n')")
io.open(p, 'w', encoding='utf-8', newline='\n').write(s.replace(old, new, 1))
print('fix: the ledger names its price and the declared date')
