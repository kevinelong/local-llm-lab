#!/usr/bin/env python3
"""Gate for the-b13917-dio-crash-under-moe-cache-fit-is-isolated.

Fails at base: results/dio-crash/readbacks.json and
docs/evidence/the-b13917-dio-crash-under-moe-cache-fit-is-isolated.md are missing.

Checks:
  - results/dio-crash/readbacks.json parses; both builds b13917 and b13876 carry a
    40-hex commit; the model is a .gguf with a 64-hex sha256; the prompt is the
    ~30K-token file (tokens in 29000..31000)
  - runs: every entry has a run name, a build, an integer exit code `rc`, an
    output-buffer device in {CPU, CUDA_Host}, and an argv list
  - at least 3 -lm dio runs per build (b13917 and b13876) with the same
    --moe-cache-fit -cmoe -c 32768 ~30K-prompt command and -lv 4 (the recorded
    run, not a diagnostic), argv identical across the runs of that build
  - at least 2 -lm mmap control runs with the same command shape and -lm mmap
  - every non-zero exit carries the CUDA error text (shared object initialization
    failed, cudaFuncSetAttribute)
  - docs/evidence/the-b13917-dio-crash-under-moe-cache-fit-is-isolated.md names
    the builds, the CUDA error text, the output-buffer device and the verdict
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "results", "dio-crash", "readbacks.json")
ev = os.path.join(ROOT, "docs", "evidence",
                  "the-b13917-dio-crash-under-moe-cache-fit-is-isolated.md")

errors = []


def fail(msg):
    errors.append(msg)


if not os.path.isfile(path):
    print("gate: FAIL - results/dio-crash/readbacks.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/the-b13917-dio-crash-under-moe-cache-fit-is-isolated.md is missing")
    sys.exit(1)
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - results JSON does not parse: %s" % exc)
    sys.exit(1)

builds = data.get("builds") or {}
for name in ("b13917", "b13876"):
    b = builds.get(name)
    if not isinstance(b, dict):
        fail("builds.%s is missing" % name)
        continue
    if not re.fullmatch(r"[0-9a-f]{40}", str(b.get("commit", ""))):
        fail("builds.%s.commit must be a 40-hex commit" % name)

model = data.get("model") or {}
if not str(model.get("file", "")).lower().endswith(".gguf"):
    fail("model.file must name a .gguf file")
if not re.fullmatch(r"[0-9a-f]{64}", str(model.get("shard1_sha256", model.get("sha256", "")))):
    fail("model shard sha256 must be a 64-hex digest")

prompt = data.get("prompt") or {}
ptoks = prompt.get("tokens")
if not isinstance(ptoks, int) or not (29000 <= ptoks <= 31000):
    fail("prompt.tokens must be the ~30K tokenized prompt, got %r" % ptoks)
if not re.fullmatch(r"[0-9a-f]{64}", str(prompt.get("sha256", ""))):
    fail("prompt.sha256 must be a 64-hex digest")

runs = data.get("runs")
if not isinstance(runs, list) or not runs:
    fail("runs must be a non-empty list")
    runs = []


def args_of(r):
    return r.get("argv") or []


def has_flag(argv, flag, value=None):
    if flag not in argv:
        return False
    if value is None:
        return True
    i = argv.index(flag)
    return i + 1 < len(argv) and argv[i + 1] == value


for r in runs:
    name = r.get("run")
    if not isinstance(name, str) or not name:
        fail("a run has no name")
        continue
    if r.get("build") not in ("b13917", "b13876"):
        fail("%s: build must be b13917 or b13876, got %r" % (name, r.get("build")))
    rc = r.get("rc")
    if not isinstance(rc, int) or isinstance(rc, bool):
        fail("%s: rc (exit code) must be an integer" % name)
    ob = r.get("output_buffer")
    if ob not in ("CPU", "CUDA_Host"):
        fail("%s: output_buffer must be CPU or CUDA_Host, got %r" % (name, ob))
    if not isinstance(r.get("argv"), list) or not r["argv"]:
        fail("%s: argv is missing" % name)
    if isinstance(rc, int) and rc != 0:
        et = str(r.get("error_text", ""))
        if "shared object initialization failed" not in et or "cudaFuncSetAttribute" not in et:
            fail("%s: non-zero exit without the CUDA error text" % name)


def group(name, build, flag, value, verbosity=4):
    sel = [r for r in runs
           if r.get("kind") == flag and r.get("build") == build and r.get("verbosity", verbosity) == verbosity]
    if len(sel) < 3:
        fail("only %d %s runs on %s (need at least 3)" % (len(sel), name, build))
    argv_is = set(tuple(args_of(r)) for r in sel)
    if len(argv_is) > 1:
        fail("%s runs on %s do not share one command (%d distinct argv)" % (name, build, len(argv_is)))
    for r in sel:
        argv = args_of(r)
        for f, v in (("--moe-cache-fit", None), ("-cmoe", None), ("-c", "32768"),
                     ("-lm", value), ("-lv", "4")):
            if not has_flag(argv, f, v):
                fail("%s: argv lacks %s %s" % (r.get("run"), f, v or ""))
        if not any("prompt30k" in a for a in argv):
            fail("%s: argv does not use the ~30K prompt file" % r.get("run"))
        if not any("Qwen4-35B-A3B-Q4_K_M" in a for a in argv):
            fail("%s: argv does not use the Qwen4 Q4_K_M pack" % r.get("run"))
    return sel


for b in ("b13917", "b13876"):
    group("-lm dio", b, "dio", "dio")

mmap_runs = [r for r in runs if r.get("kind") == "mmap"]
if len(mmap_runs) < 2:
    fail("only %d -lm mmap control runs recorded (need at least 2)" % len(mmap_runs))
for r in mmap_runs:
    argv = args_of(r)
    for f, v in (("--moe-cache-fit", None), ("-cmoe", None), ("-c", "32768"),
                 ("-lm", "mmap"), ("-lv", "4")):
        if not has_flag(argv, f, v):
            fail("%s: mmap control argv lacks %s %s" % (r.get("run"), f, v or ""))

# the debug-level crashing diagnostic must carry the driver's pinned-alloc failure chain
dbg = (data.get("diagnostics") or {}).get("debug_crash_run") or {}
pf = dbg.get("pinned_failure_lines") or []
if not pf or not any("ggml_cuda_host_malloc" in x and "pinned memory" in x for x in pf):
    fail("diagnostics.debug_crash_run lacks the ggml_cuda_host_malloc pinned-memory failure lines")
if not any("resource already mapped" in x for x in pf):
    fail("diagnostics.debug_crash_run pinned failures lack 'resource already mapped'")
if not any("shared object initialization failed" in str(dbg.get("error_text", "")) for _ in [0]):
    fail("diagnostics.debug_crash_run lacks the CUDA error text")

verdict = str(data.get("verdict", ""))
if not verdict.strip():
    fail("verdict is empty")
if "b13876" not in verdict or "b13917" not in verdict:
    fail("verdict must name both builds")

text = open(ev, encoding="utf-8").read().lower()
need = ["b13917", "b13876", "shared object initialization failed", "cudafuncsetattribute",
        "cuda_host", "cpu", "-lm dio", "-lm mmap", "--moe-cache-fit", "prompt30k",
        "ggml_cuda_host_malloc", "resource already mapped", "verdict",
        "-1073740791", "6ea86e841", "0ef1b2fa3"]
missing = [n for n in need if n not in text]
if missing:
    fail("evidence missing: %s" % ", ".join(missing))

if errors:
    print("gate: FAIL - " + "; ".join(errors))
    sys.exit(1)
print("gate: OK - dio crash runs, controls and diagnostics recorded")
sys.exit(0)
