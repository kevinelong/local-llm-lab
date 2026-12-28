#!/usr/bin/env python3
"""Gate for qwen3-8-flash-next-quant-ladder-q2-q3-q4.

Fails at base because results/qwen3.8-quant-ladder-2026-12-28.json does not exist.

Contract (declared change, 2026-12-28): the base scaffold required arms q3 and q4 to carry
n >= 3 and a numeric score. The row's own note says: "if the pack cannot be fetched, record
that arm as blocked with what was tried." So each arm must be EITHER

  measured:  n is an int >= 3 and score is numeric (int/float, not bool); or
  blocked:   status == "blocked", a non-empty string reason, a non-empty list `tried` of
             non-empty strings, and a measured shortfall in bytes:
             required_bytes numeric > 0 and free_bytes numeric >= 0 with
             required_bytes > free_bytes.

A blocked arm with no reason, no tried list, or with enough free space to have fetched it
is a FAIL, as is a measured arm with n < 3 or a non-numeric score. The verdict must be a
string that names the 99% claim; when no arm was measured it must say the claim is not
judged (contains "unverified" or "not judged", case-insensitive). The result must name the
pack/model. `--selftest` plants one defect per check in a temp directory and asserts each
is caught, plus asserts a valid measured result and a valid blocked result both pass.
"""
import json
import os
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RESULT = os.path.join(ROOT, "results", "qwen3.8-quant-ladder-2026-12-28.json")
TIERS = ("q2", "q3", "q4")


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_arm(arm):
    """Return (kind, error_or_None) for one arm dict."""
    if not isinstance(arm, dict):
        return None, "is missing or not an object"
    status = arm.get("status", "measured")
    if status == "blocked":
        if not isinstance(arm.get("reason"), str) or not arm["reason"].strip():
            return None, "blocked arm has no reason"
        tried = arm.get("tried")
        if not isinstance(tried, list) or not tried or not all(
                isinstance(t, str) and t.strip() for t in tried):
            return None, "blocked arm has no non-empty 'tried' list"
        req, free = arm.get("required_bytes"), arm.get("free_bytes")
        if not is_number(req) or req <= 0:
            return None, "blocked arm needs numeric required_bytes > 0"
        if not is_number(free) or free < 0:
            return None, "blocked arm needs numeric free_bytes >= 0"
        if req <= free:
            return None, ("blocked arm claims a shortfall but required_bytes %s <= free_bytes %s"
                          % (req, free))
        return "blocked", None
    if status != "measured":
        return None, "unknown arm status %r" % (status,)
    if not isinstance(arm.get("n"), int) or isinstance(arm.get("n"), bool) or arm["n"] < 3:
        return None, "measured arm needs n >= 3"
    if not is_number(arm.get("score")):
        return None, "measured arm needs a numeric score"
    return "measured", None


def check(data):
    """Return a list of failure strings for a parsed result object (empty = pass)."""
    if not isinstance(data, dict):
        return ["result is not a JSON object"]
    errors = []
    if not (data.get("pack") or data.get("model")):
        errors.append("result must name the pack/model")
    arms = data.get("arms")
    if not isinstance(arms, dict):
        return errors + ["result has no 'arms' object"]
    kinds = []
    for tier in TIERS:
        kind, err = check_arm(arms.get(tier))
        if err:
            errors.append("arms.%s: %s" % (tier, err))
        else:
            kinds.append(kind)
    verdict = data.get("verdict")
    if not isinstance(verdict, str) or "99" not in verdict:
        errors.append("'verdict' must state a judgement on the Q3 ~99% of Q4 claim")
    elif kinds and all(k == "blocked" for k in kinds) and not (
            "unverified" in verdict.lower() or "not judged" in verdict.lower()):
        errors.append("all arms are blocked, so the verdict must say the claim is not judged "
                      "(unverified / not judged)")
    return errors


def run(path):
    if not os.path.isfile(path):
        print("gate: FAIL - results/qwen3.8-quant-ladder-2026-12-28.json is missing")
        return 1
    try:
        data = json.load(open(path, encoding="utf-8"))
    except Exception as exc:
        print("gate: FAIL - not JSON: %s" % exc)
        return 1
    errors = check(data)
    if errors:
        for err in errors:
            print("gate: FAIL - %s" % err)
        return 1
    arms = data.get("arms", {})
    kinds = []
    for tier in TIERS:
        if isinstance(arms.get(tier), dict):
            kinds.append("%s=%s" % (tier, arms[tier].get("status", "measured")))
    print("gate: OK - Qwen3.8-Flash-Next quant ladder result (%s; verdict names the 99%% claim)"
          % ", ".join(kinds))
    return 0


GOOD_MEASURED = {
    "model": "Qwen3.8-Flash-Next",
    "arms": {
        "q2": {"n": 3, "score": 25.0},
        "q3": {"n": 3, "score": 29.7},
        "q4": {"n": 3, "score": 30.0},
    },
    "verdict": "Q3 lands at 99% of Q4 on the 30-evaluation battery (not judged for Q2)",
}

GOOD_BLOCKED = {
    "model": "Qwen3.8-Flash-Next",
    "arms": {
        t: {"status": "blocked", "n": 0, "score": None, "reason": "no pack on disk and D: is short",
            "tried": ["searched D:", "checked free space", "queried the HF API"],
            "required_bytes": 70000000000, "free_bytes": 30000000000}
        for t in TIERS
    },
    "verdict": "UNVERIFIED - the Q3 ~99% of Q4 claim is not judged: every arm is blocked",
}


def selftest():
    def mutate(base, fn):
        obj = json.loads(json.dumps(base))
        fn(obj)
        return obj

    cases = [
        ("measured arm with n=2", GOOD_MEASURED, lambda o: o["arms"]["q4"].update(n=2)),
        ("measured arm with string score", GOOD_MEASURED, lambda o: o["arms"]["q3"].update(score="29.7")),
        ("missing q3 arm", GOOD_MEASURED, lambda o: o["arms"].pop("q3")),
        ("boolean score", GOOD_MEASURED, lambda o: o["arms"]["q2"].update(score=True)),
        ("blocked with no reason", GOOD_BLOCKED, lambda o: o["arms"]["q3"].pop("reason")),
        ("blocked with empty tried", GOOD_BLOCKED, lambda o: o["arms"]["q2"].update(tried=[])),
        ("blocked but space would have sufficed", GOOD_BLOCKED,
         lambda o: o["arms"]["q4"].update(free_bytes=80000000000)),
        ("blocked without required_bytes", GOOD_BLOCKED, lambda o: o["arms"]["q2"].pop("required_bytes")),
        ("verdict without 99", GOOD_MEASURED, lambda o: o.update(verdict="Q3 equals Q4")),
        ("all blocked but verdict claims a result", GOOD_BLOCKED,
         lambda o: o.update(verdict="Q3 is at 99% of Q4")),
        ("no pack/model", GOOD_MEASURED, lambda o: o.pop("model")),
        ("unknown status", GOOD_BLOCKED, lambda o: o["arms"]["q2"].update(status="skipped")),
    ]
    failures = []
    if check(GOOD_MEASURED) or check(GOOD_BLOCKED):
        failures.append("a valid measured or blocked result was rejected: %s %s"
                        % (check(GOOD_MEASURED), check(GOOD_BLOCKED)))
    for name, base, fn in cases:
        if not check(mutate(base, fn)):
            failures.append("not caught: " + name)
    with tempfile.TemporaryDirectory() as tmp:
        if not failures:
            p = os.path.join(tmp, "broken.json")
            json.dump(mutate(GOOD_MEASURED, lambda o: o["arms"]["q3"].update(n=2)), open(p, "w"))
            if check(json.load(open(p))) == []:
                failures.append("not caught: defective file round-trip")
            try:
                check(json.loads("{not json"))
                failures.append("not caught: invalid JSON")
            except Exception:
                pass
    if failures:
        for f in failures:
            print("selftest: FAIL - %s" % f)
        return 1
    print("selftest: OK - %d planted defects caught, 2 valid results accepted" % len(cases))
    return 0


if __name__ == "__main__":
    if "--selftest" in sys.argv[1:]:
        sys.exit(selftest())
    sys.exit(run(RESULT))
