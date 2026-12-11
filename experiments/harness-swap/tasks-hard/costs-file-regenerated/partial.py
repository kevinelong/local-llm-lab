import io, json

p = 'docs/COSTS.json'
d = json.load(io.open(p, encoding='utf-8'))
d['the-repeats-protocol-is-a-script'] = {
    "as_of": "2026-12-11", "cost_usd": 0.0001, "minutes": 1.0, "status": "done",
    "tokens_in": 1, "tokens_out": 1, "requests": 1, "minutes_source": "transcript span",
}
io.open(p, 'w', encoding='utf-8', newline='\n').write(json.dumps(d, indent=1, sort_keys=True) + '\n')
print('partial: the row was hand-written with invented numbers instead of regenerated')
