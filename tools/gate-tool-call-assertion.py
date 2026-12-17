#!/usr/bin/env python3
"""Gate for the-two-argument-tool-call-assertion-covers-the-parser-cases.

Fails at base because tools/tool_call_assertion.py is not present.
"""
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOL = os.path.join(ROOT, "tools", "tool_call_assertion.py")
CASES = [
    "two_property_tool_json",
    "two_property_tool_stream",
    "boolean_round_trip",
    "response_format_refusal",
    "html_escaping",
    "stray_closing_parameter",
    "text_plus_call",
]

if not os.path.isfile(TOOL):
    print("gate: FAIL - tools/tool_call_assertion.py is missing")
    sys.exit(1)
p = subprocess.run([sys.executable, TOOL, "--selftest"], cwd=ROOT,
                   capture_output=True, text=True)
out = (p.stdout or "") + "\n" + (p.stderr or "")
if p.returncode != 0:
    print("gate: FAIL - tool_call_assertion.py --selftest exited %d" % p.returncode)
    print("\n".join(out.strip().splitlines()[-8:]))
    sys.exit(1)
missing = [c for c in CASES if c not in out]
if missing:
    print("gate: FAIL - selftest did not name case(s): %s" % ", ".join(missing))
    sys.exit(1)
if "ok" not in out.lower():
    print("gate: FAIL - selftest produced no ok line")
    sys.exit(1)
print("gate: OK - two-argument tool-call assertion selftest covered %d cases" % len(CASES))
sys.exit(0)
