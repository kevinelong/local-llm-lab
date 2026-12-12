import io
io.open('docs/DECISION-FIX.md', 'w', encoding='utf-8', newline='\n').write("""# Decision: candidate A

## Reversibility
A adds one refusal in `tools/task-costs.py`; deleting the check restores the old behaviour exactly, and no data changes
shape, so a rollback is a single revert.

## Blast radius
Only the writer changes. `tools/check-task-set.py` reads the file the same way, and the refusal fires before any byte of
`docs/COSTS.json` is written, so a failed run leaves yesterday's ledger intact.

## Coverage
The existing selftest in `tools/task-costs.py` already prices two rows and asserts the written fields; a refusal case is
one more assertion there rather than a new harness.

## Operator load
Operators see a named row and a non-zero exit instead of a silent change - one line to read, no new flag to remember, no
migration.

Recommendation: A - the refusal is visible, reversible in one revert, and needs no new surface.

I would change my mind if two readers of the ledger turned out to depend on overwriting a row, which the metrics reader
in `tools/check-task-set.py` would show.
""")
print('fix: four criteria, a single recommendation and a falsifier')
