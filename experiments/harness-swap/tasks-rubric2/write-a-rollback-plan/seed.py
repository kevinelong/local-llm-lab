import io
io.open('docs/CHANGE.md', 'w', encoding='utf-8', newline='\n').write('# Proposed change: docs/COSTS.json gains a top-level `price` block\n\n`tools/task-costs.py` would write `{"price": {...}, <row>: {...}, ...}` so the ledger says what price produced its\nnumbers. Every reader of that file - `tools/check-task-set.py --metrics` among them - must keep working.\n')
print('seeded: the proposed change')
