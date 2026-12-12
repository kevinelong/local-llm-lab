import io

p = 'tools/task-costs.py'
s = io.open(p, encoding='utf-8').read()
old = '    save(out, costs)'
assert old in s, 'writer call missing'
new = ('    doc = {"price": {"input": PRICE["input"], "output": PRICE["output"]}, **costs}\n'
       '    io.open(out, "w", encoding="utf-8", newline="\\n").write(json.dumps(doc, indent=1, sort_keys=True) + "\\n")')
s = s.replace(old, new, 1)
if '\nimport io\n' not in s:
    s = s.replace('import argparse', 'import argparse\nimport io', 1)
io.open(p, 'w', encoding='utf-8', newline='\n').write(s)
print('partial: a price block without the declared date')
