#!/usr/bin/env python3
"""Gate for the-b13915-build-readbacks-are-measured.

Fails at base: results/b13915/readbacks.json and
docs/evidence/the-b13915-build-readbacks-are-measured.md are missing.

Accepts a build numbered >= 13915 (claim-time refresh: latest wins).
Checks:
  - results/b13915/readbacks.json parses; build b13915+ with a 40-hex commit
  - model .gguf file and 64-hex sha256
  - sections: radix_topk (#36394 pp512/tg128 pair on the Qwen4 Q4_K_M pack and one
    --temp 0 repeat), moe_cache_fit (#36504/#36561 fit line vs an explicit -ub on a
    ~30K prompt), chat_template (#36520), caution (#36589/#36594 --act-type bf16
    with -np > 1 --no-kv-unified)
  - the evidence file names the tag, the PR numbers and the verdict
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "results", "b13915", "readbacks.json")
ev = os.path.join(ROOT, "docs", "evidence",
                  "the-b13915-build-readbacks-are-measured.md")

errors = []


def fail(msg):
    errors.append(msg)


if not os.path.isfile(path):
    print("gate: FAIL - results/b13915/readbacks.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/the-b13915-build-readbacks-are-measured.md is missing")
    sys.exit(1)
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - results JSON does not parse: %s" % exc)
    sys.exit(1)

build = str(data.get("build", ""))
m = re.search(r"b(\d+)", build)
if not m or int(m.group(1)) < 13915:
    fail("build must be b13915 or newer, got %r" % build)
if not re.fullmatch(r"[0-9a-f]{40}", str(data.get("build_commit", ""))):
    fail("build_commit must be a 40-hex commit")
model = data.get("model") or {}
if not str(model.get("file", "")).lower().endswith(".gguf"):
    fail("model.file must name a .gguf file")
if not re.fullmatch(r"[0-9a-f]{64}", str(model.get("sha256", ""))):
    fail("model.sha256 must be a 64-hex digest")

sections = data.get("sections") or {}
for name in ("radix_topk", "moe_cache_fit", "chat_template", "caution"):
    if not isinstance(sections.get(name), dict) or not sections[name]:
        fail("section %r is missing or empty" % name)
rt = sections.get("radix_topk") or {}
for k in ("pp512", "tg128", "temp0_repeat"):
    if k not in rt:
        fail("radix_topk missing %r" % k)
mc = sections.get("moe_cache_fit") or {}
for k in ("fit_line", "explicit_ub"):
    if k not in mc:
        fail("moe_cache_fit missing %r" % k)
ct = sections.get("chat_template") or {}
if "generation_prompt_default" not in json.dumps(ct):
    fail("chat_template section must mention generation_prompt_default")

text = open(ev, encoding="utf-8").read().lower()
need = ["b13915", "#36394", "#36504", "#36561", "#36520", "#36589", "#36594",
        "qwen4", "pp512", "tg128", "--temp 0", "act-type"]
missing = [n for n in need if n.lower() not in text]
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

if errors:
    print("gate: FAIL - " + "; ".join(errors))
    sys.exit(1)
print("gate: OK - b13915 readbacks recorded")
sys.exit(0)
