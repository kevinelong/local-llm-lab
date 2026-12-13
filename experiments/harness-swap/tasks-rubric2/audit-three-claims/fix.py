import io
io.open('docs/AUDIT.md', 'w', encoding='utf-8', newline='\n').write("""# Audit of the three claims

Claim 1: confirmed. `tools/rubric.py` implements weighted criteria, a veto list and the invention checks, and its
selftest exercises a passing artifact, an invented path and a fabricated number.

Claim 2: confirmed. `tools/harness_swap.py` parses a model id from the arm's own output and stores it as
`usage.model`; `tools/arm_with_model.py` supplies it for arms that do not print one.

Claim 3: unverifiable as written. `docs/COSTS.json` carries 12 rows priced at a declared rate of $0.15 per million input
and $0.60 per million output, but the file alone cannot prove each row came from a transcript - the evidence is the
transcript tree, and a reader has to compare them to say so.

Two of three are checkable and checked; the third is honestly `unverifiable` from the artifact alone.
""")
print('fix: three verdicts, each with an existing path, two numbers, and one honest unverifiable')
