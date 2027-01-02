#!/usr/bin/env python3
"""Gate for muse-glimmer-true8gb-quantization-improvement.

Fails at base because the result JSON and evidence note do not exist. Once written it checks
that the baseline was evaluated (WikiText-2 + holdout KLD/PPL/top-1, 30-task battery, 32K q8_0
fit, speed), that an accepted candidate is no larger than the current 8,048,719,488 B file, was
not requantized from the existing GPTQ GGUF, shows a strict quality improvement with no
regression on the other metrics, passes >= the baseline 30/30 battery, still fits the 8 GB card
at 32K q8_0 (<= 8,000 MiB used, >= 100 MiB free), and stays within 95 % of baseline speed; or
that the outcome is explicitly blocked with a reason and a tried list. The plan is
docs/MUSE-GLIMMER-QUANT-IMPROVEMENT-PLAN-2027-01-01.md.
"""
import copy
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLAN = os.path.join(ROOT, "docs", "MUSE-GLIMMER-QUANT-IMPROVEMENT-PLAN-2027-01-01.md")
RES = os.path.join(ROOT, "results", "muse-glimmer-true8gb-quantization-improvement-2027-01-01.json")
EV = os.path.join(ROOT, "docs", "evidence", "muse-glimmer-true8gb-quantization-improvement.md")

BASELINE_BYTES = 8048719488
BASELINE_SHA256 = "99db661508e49ec7678f360c60a3182c314bd2d796bfbb61c6d107652e0be70f"
SHA256 = re.compile(r"^[0-9a-f]{64}$")
METRIC_KEYS = ("ppl", "mean_kld", "median_kld", "top1")
LOWER_IS_BETTER = ("ppl", "mean_kld", "median_kld")
SPEED_KEYS = ("pp512", "tg128", "long_pp", "long_tg")


def number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_metrics(block, where, errors):
    if not isinstance(block, dict):
        errors.append("%s is missing or not an object" % where)
        return False
    ok = True
    for key in METRIC_KEYS:
        value = block.get(key)
        if not number(value):
            errors.append("%s.%s is not numeric" % (where, key))
            ok = False
    if ok:
        if block["ppl"] <= 0:
            errors.append("%s.ppl must be > 0" % where)
            ok = False
        if block["mean_kld"] < 0 or block["median_kld"] < 0:
            errors.append("%s KLD values must be >= 0" % where)
            ok = False
        if not 0 <= block["top1"] <= 100:
            errors.append("%s.top1 must be in 0..100" % where)
            ok = False
    return ok


def check_speed(block, where, errors):
    if not isinstance(block, dict):
        errors.append("%s is missing or not an object" % where)
        return False
    ok = True
    for key in SPEED_KEYS:
        value = block.get(key)
        if not number(value) or value <= 0:
            errors.append("%s.%s is not a positive number" % (where, key))
            ok = False
    return ok


def check_fit(block, where, errors):
    if not isinstance(block, dict):
        errors.append("%s is missing or not an object" % where)
        return False
    ok = True
    if block.get("context") != 32768:
        errors.append("%s.context must be 32768" % where)
        ok = False
    if block.get("kv") != "q8_0":
        errors.append("%s.kv must be q8_0" % where)
        ok = False
    for key in ("vram_used_mib", "vram_free_mib"):
        if not number(block.get(key)) or block[key] < 0:
            errors.append("%s.%s is not numeric" % (where, key))
            ok = False
    return ok


def check_battery(block, where, errors):
    if not isinstance(block, dict):
        errors.append("%s is missing or not an object" % where)
        return False
    ok = True
    for key in ("passed", "possible"):
        if not isinstance(block.get(key), int) or isinstance(block.get(key), bool):
            errors.append("%s.%s is not an int" % (where, key))
            ok = False
    if ok and block["possible"] != 30:
        errors.append("%s.possible must be 30 (10 tasks x 3 runs)" % where)
        ok = False
    if ok and not 0 <= block["passed"] <= block["possible"]:
        errors.append("%s.passed must be in 0..possible" % where)
        ok = False
    return ok


def check_baseline(data, errors):
    base = data.get("baseline")
    if not isinstance(base, dict):
        errors.append("baseline is missing or not an object")
        return None
    if not str(base.get("path") or "").strip():
        errors.append("baseline.path is missing")
    if base.get("bytes") != BASELINE_BYTES:
        errors.append("baseline.bytes must be %d" % BASELINE_BYTES)
    if base.get("sha256") != BASELINE_SHA256:
        errors.append("baseline.sha256 must be the current True-8GB file digest")
    if not str(base.get("engine") or "").strip():
        errors.append("baseline.engine is missing")
    check_metrics(base.get("wikitext2"), "baseline.wikitext2", errors)
    check_metrics(base.get("holdout"), "baseline.holdout", errors)
    check_battery(base.get("battery"), "baseline.battery", errors)
    if check_fit(base.get("fit32k"), "baseline.fit32k", errors):
        pass
    check_speed(base.get("speed"), "baseline.speed", errors)
    return base


def check_candidate(cand, base, index, errors):
    where = "candidates[%d]" % index
    if not isinstance(cand, dict):
        errors.append("%s is not an object" % where)
        return
    if not str(cand.get("path") or "").strip():
        errors.append("%s.path is missing" % where)
    size = cand.get("bytes")
    if not isinstance(size, int) or isinstance(size, bool) or size <= 0:
        errors.append("%s.bytes is not a positive int" % where)
    elif size > BASELINE_BYTES:
        errors.append("%s.bytes %d exceeds the baseline budget %d" % (where, size, BASELINE_BYTES))
    sha = str(cand.get("sha256") or "")
    if not SHA256.fullmatch(sha):
        errors.append("%s.sha256 is not a 64-hex digest" % where)
    elif sha == BASELINE_SHA256:
        errors.append("%s.sha256 equals the baseline file (no new candidate)" % where)
    if not str(cand.get("built_from") or "").strip():
        errors.append("%s.built_from is missing" % where)
    if cand.get("requantized_from_existing") is not False:
        errors.append("%s.requantized_from_existing must be false (do not requantize the GPTQ GGUF)"
                      % where)
    if not str(cand.get("quantize_command") or "").strip():
        errors.append("%s.quantize_command is missing" % where)
    metrics_ok = True
    for name in ("wikitext2", "holdout"):
        metrics_ok = check_metrics(cand.get(name), "%s.%s" % (where, name), errors) and metrics_ok
        if not metrics_ok or not isinstance(base.get(name), dict):
            continue
        for key in LOWER_IS_BETTER:
            if cand[name][key] > base[name][key] + 1e-9:
                errors.append("%s.%s.%s %s worse than baseline %s"
                              % (where, name, key, cand[name][key], base[name][key]))
        if cand[name]["top1"] < base[name]["top1"] - 1e-9:
            errors.append("%s.%s.top1 %s worse than baseline %s"
                          % (where, name, cand[name]["top1"], base[name]["top1"]))
    if metrics_ok and isinstance(base, dict):
        strict = False
        for name in ("wikitext2", "holdout"):
            for key in LOWER_IS_BETTER:
                if cand[name][key] < base[name][key] - 1e-9:
                    strict = True
            if cand[name]["top1"] > base[name]["top1"] + 1e-9:
                strict = True
        if not strict:
            errors.append("%s shows no strict quality improvement over baseline" % where)
    bat = cand.get("battery")
    if check_battery(bat, "%s.battery" % where, errors):
        base_bat = base.get("battery") if isinstance(base, dict) else None
        if isinstance(base_bat, dict) and isinstance(base_bat.get("passed"), int):
            if bat["passed"] < base_bat["passed"]:
                errors.append("%s.battery.passed %d below baseline %d"
                              % (where, bat["passed"], base_bat["passed"]))
    if check_fit(cand.get("fit32k"), "%s.fit32k" % where, errors):
        fit = cand["fit32k"]
        if fit["vram_used_mib"] > 8000:
            errors.append("%s.fit32k.vram_used_mib %s > 8000" % (where, fit["vram_used_mib"]))
        if fit["vram_free_mib"] < 100:
            errors.append("%s.fit32k.vram_free_mib %s < 100" % (where, fit["vram_free_mib"]))
    speed = cand.get("speed")
    if check_speed(speed, "%s.speed" % where, errors):
        base_speed = base.get("speed") if isinstance(base, dict) else None
        if isinstance(base_speed, dict):
            for key in SPEED_KEYS:
                b = base_speed.get(key)
                if number(b) and b > 0 and speed[key] < 0.95 * b:
                    errors.append("%s.speed.%s %s is below 95%% of baseline %s"
                                  % (where, key, speed[key], b))


def check_evidence(text, outcome, errors):
    low = text.lower()
    if "one inference" not in low:
        errors.append("evidence note must state the one-inference rule")
    if "32k" not in low:
        errors.append("evidence note must discuss the 32K q8_0 fit")
    if "battery" not in low:
        errors.append("evidence note must discuss the 30-task battery")
    if "baseline" not in low:
        errors.append("evidence note must discuss the baseline")
    if "muse glimmer" not in low:
        errors.append("evidence note must name Muse Glimmer")
    if outcome == "improved":
        for token in ("kld", "perplexity", "sha256"):
            if token not in low:
                errors.append("evidence note must discuss %r" % token)
    else:
        if "blocked" not in low:
            errors.append("evidence note must state the blocked outcome")
        if "tried" not in low and "attempted" not in low:
            errors.append("evidence note must discuss what was tried")


def check_result(data, evidence_text):
    errors = []
    if not isinstance(data, dict):
        return ["result JSON is not an object"]
    model = str(data.get("model") or "")
    if "muse" not in model.lower() or "glimmer" not in model.lower():
        errors.append("model must name Muse Glimmer")
    outcome = data.get("outcome")
    if outcome not in ("improved", "blocked"):
        errors.append("outcome must be 'improved' or 'blocked'")
    base = check_baseline(data, errors)
    if outcome == "improved":
        cands = data.get("candidates")
        if not isinstance(cands, list) or not cands:
            errors.append("outcome is improved but candidates is missing or empty")
        else:
            for i, cand in enumerate(cands):
                check_candidate(cand, base, i, errors)
    elif outcome == "blocked":
        reason = data.get("blocked_reason")
        if not isinstance(reason, str) or not reason.strip():
            errors.append("blocked outcome needs a non-empty blocked_reason")
        tried = data.get("tried")
        if not isinstance(tried, list) or not tried or not all(isinstance(t, str) and t.strip()
                                                               for t in tried):
            errors.append("blocked outcome needs a non-empty tried list of strings")
    check_evidence(evidence_text, outcome, errors)
    return errors


def run_gate():
    if not os.path.isfile(PLAN):
        return ["plan document is missing: docs/MUSE-GLIMMER-QUANT-IMPROVEMENT-PLAN-2027-01-01.md"]
    if not os.path.isfile(RES):
        return ["result JSON is missing: results/muse-glimmer-true8gb-quantization-improvement-2027-01-01.json"]
    if not os.path.isfile(EV):
        return ["evidence note is missing: docs/evidence/muse-glimmer-true8gb-quantization-improvement.md"]
    try:
        data = json.load(open(RES, encoding="utf-8"))
    except Exception as exc:
        return ["result JSON unreadable: %s" % exc]
    try:
        text = open(EV, encoding="utf-8").read()
    except Exception as exc:
        return ["evidence note unreadable: %s" % exc]
    return check_result(data, text)


GOOD = {
    "model": "Muse-Glimmer-1.5-30B-True8GB",
    "outcome": "improved",
    "baseline": {
        "path": "C:/Users/kevin/models/muse-glimmer-1.5-30b-true8gb/muse-glimmer-1.5-30b-true8gb-gptq.gguf",
        "bytes": BASELINE_BYTES,
        "sha256": BASELINE_SHA256,
        "engine": "llama.cpp b13810 2bbde6cd1",
        "wikitext2": {"ppl": 9.7481, "mean_kld": 0.3851, "median_kld": 0.1451, "top1": 76.61},
        "holdout": {"ppl": 10.2392, "mean_kld": 0.23316, "median_kld": 0.1000, "top1": 83.64},
        "battery": {"passed": 27, "possible": 30},
        "fit32k": {"context": 32768, "kv": "q8_0", "vram_used_mib": 7577, "vram_free_mib": 380},
        "speed": {"pp512": 685.68, "tg128": 26.45, "long_pp": 726.08, "long_tg": 22.21},
    },
    "candidates": [{
        "path": "C:/Users/kevin/models/muse-glimmer-1.5-30b-improved/improved.gguf",
        "bytes": 8048000000,
        "sha256": "a" * 64,
        "built_from": "meta-models/Muse-Glimmer-1.5-30B BF16",
        "requantized_from_existing": False,
        "quantize_command": "llama-quantize.exe source.gguf out.gguf --target-size 8048719488 --target-scoring measured --imatrix imatrix.gguf",
        "wikitext2": {"ppl": 9.50, "mean_kld": 0.370, "median_kld": 0.140, "top1": 77.0},
        "holdout": {"ppl": 10.10, "mean_kld": 0.220, "median_kld": 0.095, "top1": 84.0},
        "battery": {"passed": 27, "possible": 30},
        "fit32k": {"context": 32768, "kv": "q8_0", "vram_used_mib": 7600, "vram_free_mib": 300},
        "speed": {"pp512": 700.0, "tg128": 25.5, "long_pp": 700.0, "long_tg": 21.5},
    }],
}
GOOD_EV = ("Muse Glimmer baseline evaluation; KLD and perplexity; battery; 32K q8_0 fit; "
           "one inference rule; sha256; baseline.")
GOOD_BLOCKED = {
    "model": "Muse-Glimmer-1.5-30B-True8GB",
    "outcome": "blocked",
    "baseline": copy.deepcopy(GOOD["baseline"]),
    "blocked_reason": "official BF16 weights unavailable on machines with enough RAM",
    "tried": ["checked HF gated access", "measured baseline on laptop"],
}
GOOD_BLOCKED_EV = ("Muse Glimmer evaluation on the baseline; KLD; battery; 32K; one inference; "
                   "blocked outcome; tried fetching official weights.")


def selftest():
    failures = []
    if check_result(GOOD, GOOD_EV):
        failures.append("GOOD rejected: %s" % check_result(GOOD, GOOD_EV))
    blocked_ok = check_result(GOOD_BLOCKED, GOOD_BLOCKED_EV)
    # blocked fixture lacks "perplexity" only needed for improved; ensure it passes
    if blocked_ok:
        failures.append("BLOCKED rejected: %s" % blocked_ok)

    def bad(label, mutate, evidence=GOOD_EV):
        data = copy.deepcopy(GOOD)
        mutate(data)
        errs = check_result(data, evidence)
        if not errs:
            failures.append("defect not caught: %s" % label)

    bad("candidate larger than baseline", lambda d: d["candidates"][0].update(bytes=BASELINE_BYTES + 1))
    bad("candidate requantized", lambda d: d["candidates"][0].update(requantized_from_existing=True))
    bad("candidate KLD regression", lambda d: d["candidates"][0]["wikitext2"].update(mean_kld=0.50))
    bad("candidate top-1 regression", lambda d: d["candidates"][0]["holdout"].update(top1=80.0))
    bad("candidate battery regression",
        lambda d: d["candidates"][0]["battery"].update(passed=26))
    bad("candidate VRAM over 8000",
        lambda d: d["candidates"][0]["fit32k"].update(vram_used_mib=8100))
    bad("candidate free VRAM under 100",
        lambda d: d["candidates"][0]["fit32k"].update(vram_free_mib=99))
    bad("candidate speed under 95%",
        lambda d: d["candidates"][0]["speed"].update(long_tg=20.0))
    bad("candidate same sha as baseline",
        lambda d: d["candidates"][0].update(sha256=BASELINE_SHA256))
    bad("no strict improvement",
        lambda d: d["candidates"][0].update(wikitext2=copy.deepcopy(d["baseline"]["wikitext2"]),
                                           holdout=copy.deepcopy(d["baseline"]["holdout"])))
    bad("baseline bytes wrong", lambda d: d["baseline"].update(bytes=1))
    bad("missing evidence keyword", lambda d: None,
        evidence="Muse Glimmer baseline evaluation; KLD and perplexity; battery; one inference; sha256.")
    d = copy.deepcopy(GOOD_BLOCKED)
    d["tried"] = []
    if not check_result(d, GOOD_BLOCKED_EV):
        failures.append("defect not caught: blocked with empty tried")
    if failures:
        for line in failures:
            print("gate selftest: FAIL - %s" % line)
        return 1
    print("gate selftest: ok (good candidate and blocked pass; 13 defects named)")
    return 0


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        return selftest()
    errors = run_gate()
    if errors:
        print("gate: FAIL - %s" % errors[0])
        return 1
    print("gate: OK - Muse Glimmer True-8GB quant improvement result and evidence are recorded")
    return 0


if __name__ == "__main__":
    sys.exit(main())
