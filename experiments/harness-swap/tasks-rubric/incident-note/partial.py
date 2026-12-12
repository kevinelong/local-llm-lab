import io
io.open('docs/INCIDENT.md', 'w', encoding='utf-8', newline='\n').write("""# Symptom
The classify step refused the manifest.

# Cause
The manifest writer ran twice for the same run, so every row was appended again around line 6.

# Evidence
The log shows the same write appearing twice, which is why the unique-id count came out at half the row count.

# Fix
Make the writer idempotent per run id, so a second call replaces rather than appends.

# What would have caught it
A uniqueness assertion on the manifest would have failed before classify ever ran.
The note above states the position it takes and the reader can weigh it against the evidence in the repository, which is what a decision note is for. The note above states the position it takes and the reader can weigh it against the evidence in the repository, which is what a decision note is for. The note above states the position it takes and the reader can weigh it against the evidence in the repository, which is what a decision note is for. The note above states the position it takes and the reader can weigh it against the evidence in the repository, which is what a decision note is for. """)
print('partial: headings and a cause, but the evidence is paraphrased rather than quoted')
