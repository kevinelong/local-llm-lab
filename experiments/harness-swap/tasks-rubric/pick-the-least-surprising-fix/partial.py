import io

body = """# Decision

Recommendation: A is the smallest change. It refuses a second write instead of hiding it, and the file it touches is
already the only writer of the ledger.

Candidate B adds a flag nobody asked for, and a flag that keeps the silent overwrite by default leaves the defect in
place for anyone who does not know about it. Candidate C changes the shape of the ledger that the metrics reader already
depends on, which is more surface than the defect deserves.

The tests in the repository already cover the writer, so a refusal is cheap to add and cheap to remove. I have not
measured the operator impact of a non-zero exit, and I have not checked whether any reader in the repository expects a
row to be rewritten in place.

The reasoning above weighs the three options against what each one costs to add and to remove, and it settles on the
candidate that changes one function and no data. A reader can check the claims against the files named above.
"""
io.open('docs/DECISION-FIX.md', 'w', encoding='utf-8', newline='\n').write(body)
print('partial: a recommendation with no criteria sections and no falsifier')
