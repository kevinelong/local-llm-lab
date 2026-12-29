#!/usr/bin/env python3
"""Gate for the-latest-llamacpp-tag-b13801-is-benchmarked-with-moe-cache-host-mib.

Fails at base because results/b13801/moe-cache-host.json does not exist.
Accepts a build numbered >= 13801 (claim-time refresh: latest wins).

Checks the acceptance fields end to end:
- results/b13801/moe-cache-host.json parses; build b13801+ with a 40-hex commit
- model file (.gguf) and a 64-hex sha256, matching the shard table
- arms ub32 and ub512 each carry a full command line (with --moe-cache-mib,
  --moe-cache-host-mib and their -ub value), numeric pp512 and tg128 statistics
  (mean/min/max/sd/n), and the host-tier readback (allocated + lines)
- gates before/after >= 9 GiB free physical and >= 8 GiB commit free
- docs/evidence/b13801-moe-cache-host.md states host, moe-cache, ub 32, ub 512,
  verdict, gates and the arm means/spreads
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
path = os.path.join(ROOT, "results", "b13801", "moe-cache-host.json")
ev = os.path.join(ROOT, "docs", "evidence", "b13801-moe-cache-host.md")

errors = []


def fail(msg):
    errors.append(msg)


if not os.path.isfile(path):
    print("gate: FAIL - results/b13801/moe-cache-host.json is missing")
    sys.exit(1)
if not os.path.isfile(ev):
    print("gate: FAIL - docs/evidence/b13801-moe-cache-host.md is missing")
    sys.exit(1)
try:
    data = json.load(open(path, encoding="utf-8"))
except Exception as exc:
    print("gate: FAIL - results JSON does not parse: %s" % exc)
    sys.exit(1)

text = json.dumps(data)
build = str(data.get("build", ""))
m = re.search(r"b(\d+)", build)
if not m or int(m.group(1)) < 13801:
    fail("build must be b13801 or newer, got %r" % build)
commit = str(data.get("build_commit", ""))
if not re.fullmatch(r"[0-9a-f]{40}", commit):
    fail("build_commit must be a 40-hex commit, got %r" % commit)

model = data.get("model") or {}
mfile = str(model.get("file", ""))
if not mfile.lower().endswith(".gguf"):
    fail("model file must name a .gguf file, got %r" % mfile)
msha = str(model.get("sha256", ""))
if not re.fullmatch(r"[0-9a-f]{64}", msha):
    fail("model sha256 must be a 64-hex digest, got %r" % msha)
shards = model.get("shards") or []
if not shards or not any(s.get("sha256") == msha for s in shards):
    fail("model shard table must carry the named sha256")

arms = data.get("arms") or {}
for key, ub in (("ub32", "32"), ("ub512", "512")):
    arm = arms.get(key)
    if not isinstance(arm, dict):
        fail("arms.%s is missing" % key)
        continue
    cmd = str(arm.get("command_line", ""))
    if not cmd:
        fail("arms.%s.command_line is empty" % key)
    for token in ("--moe-cache-mib", "--moe-cache-host-mib", "-ub " + ub, "-m "):
        if token not in cmd:
            fail("arms.%s.command_line lacks %r" % (key, token))
    if not re.search(r"\.gguf\b", cmd):
        fail("arms.%s.command_line lacks the model file" % key)
    for metric in ("pp512", "tg128"):
        st = arm.get(metric)
        if not isinstance(st, dict):
            fail("arms.%s.%s missing" % (key, metric))
            continue
        for f in ("mean", "min", "max", "sd"):
            if not isinstance(st.get(f), (int, float)):
                fail("arms.%s.%s.%s must be numeric" % (key, metric, f))
        if not isinstance(st.get("n"), int) or st.get("n") < 1:
            fail("arms.%s.%s.n must be >= 1" % (key, metric))
    if arm.get("host_tier_allocated") is not True:
        fail("arms.%s.host_tier_allocated must be true (host tier read back)" % key)
    lines = arm.get("host_tier_lines_readback") or []
    joined = "\n".join(str(l) for l in lines)
    if "MoE host cache size" not in joined:
        fail("arms.%s lacks the 'MoE host cache size' readback line" % key)
    if "host hits =" not in joined:
        fail("arms.%s lacks the 'host hits =' readback line" % key)

gates = data.get("gates") or {}
floors = gates.get("floors") or {}
if floors.get("free_physical_gib") != 9 or floors.get("commit_free_gib") != 8:
    fail("gates.floors must be 9 GiB physical and 8 GiB commit")
for name in ("session_before", "session_after"):
    g = gates.get(name)
    if not isinstance(g, dict):
        fail("gates.%s missing" % name)
        continue
    if not isinstance(g.get("free_physical_gib"), (int, float)) or g["free_physical_gib"] < 9:
        fail("gates.%s.free_physical_gib must be >= 9" % name)
    if not isinstance(g.get("commit_free_gib"), (int, float)) or g["commit_free_gib"] < 8:
        fail("gates.%s.commit_free_gib must be >= 8" % name)
if gates.get("all_arms_above_floors") is not True:
    fail("gates.all_arms_above_floors must be true")

evtext = open(ev, encoding="utf-8").read().lower()
for word in ("host", "moe-cache", "ub 32", "ub 512", "verdict", "spread", "gates", "host hits"):
    if word not in evtext:
        fail("evidence must state %r" % word)
for key in ("ub32", "ub512"):
    arm = arms.get(key)
    if isinstance(arm, dict):
        for metric in ("pp512", "tg128"):
            st = arm.get(metric)
            if isinstance(st, dict) and isinstance(st.get("mean"), (int, float)):
                s = "%.2f" % st["mean"]
                if s not in evtext:
                    fail("evidence must quote arms.%s.%s mean %s" % (key, metric, s))

if errors:
    for e in errors:
        print("gate: FAIL - %s" % e)
    sys.exit(1)
print("gate: OK - %s host MoE cache pair recorded (ub32 pp512 %.2f / tg128 %.2f; ub512 pp512 %.2f / tg128 %.2f)"
      % (build, arms["ub32"]["pp512"]["mean"], arms["ub32"]["tg128"]["mean"],
         arms["ub512"]["pp512"]["mean"], arms["ub512"]["tg128"]["mean"]))
sys.exit(0)
