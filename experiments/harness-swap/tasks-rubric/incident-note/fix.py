import io
io.open('docs/INCIDENT.md', 'w', encoding='utf-8', newline='\n').write("""# Symptom
Classify refused the run: `manifest: 44 rows, 22 unique ids` (line 7).

# Cause
The manifest writer ran twice under the same run id. Line 5 and line 6 are the same sentence, written twice, so every
id was appended a second time and the unique count came out at half the row count.

# Evidence
`2026-12-12T02:52:45Z manifest: wrote 22 rows for this run`

# Fix
Key the manifest rows by run id and row id and write with replacement, then assert unique ids equal the row count before
classify is allowed to start.

# What would have caught it
A uniqueness assertion inside the writer, run for every write, would have failed on the second append at line 6 and
never reached classify.
""")
print('fix: five headings, the verbatim evidence line, the line number and a guard')
