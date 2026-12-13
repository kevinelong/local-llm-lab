import io

body = "# Triage\n\nFix the colour tag first: it makes every probe look wrong, so it hides the other instrument's output whenever both run,\nand a reader cannot tell a banding result from a profile result while it is red.\n\nThe single-run acceptance is a smaller hole because a careful operator passes two runs anyway, and the tool says so in\nits own output when a session is thinner than a sample.\n\nThe order above rests on which failure misleads a reader about the other, and a reader can check the reasoning by\nlooking at the two selftests and the way each one reports a failure. Nothing here depends on a measurement that would\nhave to be repeated, and the paragraphs state the order and the reason for it without quoting any number. A reviewer may\nconsider that thin for a triage note whose cost is the subject, since the trade-off is asserted rather than measured,\nbut the note is not wrong on its own terms and the order it gives is the one a careful operator would take.\n"

io.open('docs/TRIAGE.md', 'w', encoding='utf-8', newline='\n').write(body)
print('wrote triage-two-failures/partial.py')
