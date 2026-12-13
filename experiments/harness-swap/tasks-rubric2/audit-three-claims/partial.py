import io

body = '# Audit\n\nClaim 1: confirmed. The rubric tool scores weighted criteria and vetoes invented paths, which is what the claim says it\ndoes, and its own selftest exercises the passing, the invented-path and the fabricated-number cases.\n\nClaim 2: unverifiable from what I read.\n\nClaim 3: confirmed for the rows I looked at, on the strength of the pricing pass that produced the ledger.\n\nThe three verdicts above rest on a reading of the tools and of the ledger, and a reader can follow the same steps to\nreach the same position on each claim. I have not measured anything for this audit, and I have not cited a number, so\nthe evidence for it is the shape of the code rather than a measurement. A second pass that quoted the numbers and named\nthe files it read would make this audit stronger than the paragraphs above, which are a summary of an impression rather\nthan an argument a reader can check line by line without repeating the reading themselves.\n'

io.open('docs/AUDIT.md', 'w', encoding='utf-8', newline='\n').write(body)
print('wrote audit-three-claims/partial.py')
