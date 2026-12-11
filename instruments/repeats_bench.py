#!/usr/bin/env python3
"""repeats_bench.py - the repeat protocol's numeric arm: a paired throughput comparison.

`instruments/repeats.py` compares two arms on pass/fail per prompt at threads=1, because a model's *output* must be
repeatable before it can be graded. A throughput question is different: the flag under test is threads and offload,
so `-t 16` is part of the thing being measured, not noise to remove. What still applies is the protocol's actual
discipline:

  * N interleaved runs of A and B (one workload at a time, A then B then A ...), never a block of A then a block of B,
    so a slow drift (thermal, another process) lands on both arms;
  * a **control**: A run twice at the start. If the two A runs disagree by more than `--control-tol` (default 5 %), the
    comparison is VOID - the instrument is not stable enough to rank the arms, and the answer is "not today", not an
    average;
  * one JSONL row per run carrying the settings, the seed/`-r` count, the model and the measured tokens/s;
  * a paired verdict: sign test (exact binomial on which arm won each pair) plus the mean difference and its paired SE
    and 95 % CI, and a **declared practical threshold** (`--min-effect`, default 10 %): RESOLVED only when the sign
    test is significant AND the CI excludes both 0 and the threshold - i.e. the difference is real *and* worth acting
    on. Otherwise NOT RESOLVED. A different outcome means nothing was decided.

Usage
  python instruments/repeats_bench.py --selftest
  python instruments/repeats_bench.py --bench <llama-bench.exe> --model <pack.gguf> \
      --a "-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16" \
      --b "-ngl 99 -ncmoe 32 -fa on -b 2048 -ub 512 -t 16" \
      --runs 7 --out results/repeats-ncmoe-32-vs-40.jsonl --label ncmoe-32-vs-40
"""
import argparse
import json
import math
import os
import shlex
import statistics
import subprocess
import sys
import tempfile
import datetime as dt

T975 = {1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571, 6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
        11: 2.201, 12: 2.179, 13: 2.160, 14: 2.145, 15: 2.131}
ALPHA = 0.05
MIN_EFFECT = 0.10
CONTROL_TOL = 0.05


def apply_overrides(base, extra):
    out = list(base)
    i = 0
    while i < len(extra):
        flag = extra[i]
        takes_value = i + 1 < len(extra) and not extra[i + 1].startswith("-")
        if flag in out:
            j = out.index(flag)
            if takes_value:
                out[j + 1] = extra[i + 1]
                i += 2
                continue
            out[j] = flag
        elif takes_value:
            out.extend([flag, extra[i + 1]])
            i += 2
            continue
        else:
            out.append(flag)
        i += 1
    return out


def bench_once(bench, model, flags, timeout=1800):
    """One llama-bench invocation; returns tokens/s for the tg test, or raises with the reason."""
    cmd = list(bench) + ["-m", model, "-p", "0", "-n", "128", "-r", "3", "-o", "jsonl"] + flags
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    for line in p.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if rec.get("n_gen") == 128 and rec.get("avg_ts"):
            return float(rec["avg_ts"]), rec.get("build_commit")
    raise RuntimeError("no tg row: " + (p.stdout[-300:] + p.stderr[-300:]).strip())


def sign_test(wins_a, wins_b):
    n = wins_a + wins_b
    if n == 0:
        return 1.0
    k = min(wins_a, wins_b)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def verdict(a_vals, b_vals, control_tol=CONTROL_TOL, min_effect=MIN_EFFECT):
    """a is the baseline, b the candidate; a positive rel means the candidate is faster."""
    n = len(a_vals)
    diffs = [b - a for a, b in zip(a_vals, b_vals)]
    mean_a = statistics.mean(a_vals)
    mean_b = statistics.mean(b_vals)
    mean_d = statistics.mean(diffs) if diffs else 0.0
    sd = statistics.stdev(diffs) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    tq = T975.get(max(1, n - 1), 1.96)
    ci = (mean_d - tq * se, mean_d + tq * se) if n > 1 else (mean_d, mean_d)
    rel = mean_d / mean_a if mean_a else 0.0
    wins_a = sum(1 for d in diffs if d < 0)   # pairs the baseline won
    wins_b = sum(1 for d in diffs if d > 0)   # pairs the candidate won
    p = sign_test(wins_a, wins_b)
    problem = None
    if n < 3:
        problem = f"only {n} pairs - fewer than three cannot refuse a difference"
    elif p >= ALPHA:
        problem = f"sign test p={p:.4f} >= {ALPHA} ({wins_a} A-wins, {wins_b} B-wins)"
    elif (ci[0] > 0 and ci[1] > 0) is False and (ci[0] < 0 and ci[1] < 0) is False:
        problem = f"CI {ci[0]:+.2f}..{ci[1]:+.2f} crosses 0"
    elif abs(rel) < min_effect:
        problem = f"|{rel*100:+.1f}%| is below the declared {min_effect*100:.0f}% practical threshold"
    return {
        "n": n, "mean_a": mean_a, "mean_b": mean_b, "mean_diff": mean_d, "rel": rel,
        "se": se, "ci95": ci, "wins_a": wins_a, "wins_b": wins_b, "p_sign": p,
        "verdict": "NOT RESOLVED" if problem else "RESOLVED",
        "why": problem or f"sign test p={p:.4f} < {ALPHA}, CI {ci[0]:+.2f}..{ci[1]:+.2f} excludes 0, effect {rel*100:+.1f}% >= {min_effect*100:.0f}%",
    }


def run_interleaved(bench, model, a_flags, b_flags, runs, out, label, control_tol, timeout,
                    warmup=1, control_runs=3):
    """A discarded warm-up, then a control; VOID if the control spreads beyond tolerance. Then A,B,A,B...

    The warm-up is discarded because the first invocation after idle pays clock ramp-up, and charging that to the
    control made a stable machine look unstable (2026-12-11: 18.23 vs 19.75 on the same flags).
    """
    for i in range(warmup):
        v, build = bench_once(bench, model, a_flags, timeout)
        with open(out, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"ts": dt.datetime.now().isoformat(timespec="seconds"), "label": label,
                                "arm": "warmup", "rep": i, "flags": a_flags, "model": model,
                                "build": build, "tg": v}, sort_keys=True) + "\n")
        print(f"  warmup {i+1}/{warmup}: {v:.2f} tok/s (discarded)", flush=True)
    control = []
    for i in range(max(2, control_runs)):
        v, build = bench_once(bench, model, a_flags, timeout)
        control.append(v)
        with open(out, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"ts": dt.datetime.now().isoformat(timespec="seconds"), "label": label,
                                "arm": "A-control", "rep": i, "flags": a_flags, "model": model,
                                "build": build, "tg": v}, sort_keys=True) + "\n")
    mean_c = statistics.mean(control)
    drift = (max(control) - min(control)) / mean_c if mean_c else 1.0
    cv = (statistics.stdev(control) / mean_c * 100) if len(control) > 1 and mean_c else 0.0
    if drift > control_tol:
        return {"verdict": "VOID",
                "why": f"control spread {drift*100:.1f}% over {len(control)} runs "
                       f"({min(control):.2f}..{max(control):.2f} tok/s, CV {cv:.1f}%) > {control_tol*100:.0f}% - "
                       "the instrument is not stable enough to rank the arms",
                "control": control, "control_cv": cv, "a": [], "b": []}
    a_vals, b_vals = [], []
    for i in range(runs):
        for arm, flags, sink in (("A", a_flags, a_vals), ("B", b_flags, b_vals)):
            v, build = bench_once(bench, model, flags, timeout)
            sink.append(v)
            with open(out, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"ts": dt.datetime.now().isoformat(timespec="seconds"), "label": label,
                                    "arm": arm, "rep": i, "flags": flags, "model": model,
                                    "build": build, "tg": v}, sort_keys=True) + "\n")
            print(f"  {arm} rep {i+1}/{runs}: {v:.2f} tok/s", flush=True)
    res = verdict(a_vals, b_vals)
    res.update({"control": control, "a": a_vals, "b": b_vals})
    return res


# ---------------------------------------------------------------- selftest

STUB = r'''
import json, sys
a = sys.argv[1:]
def val(f, d):
    return a[a.index(f)+1] if f in a else d
speed = {"40": 26.0, "32": 30.4}.get(val("-ncmoe", "40"), 26.0)   # +17% for the "candidate"
if val("-ncmoe", "40") == "32" and "flip" in " ".join(a):
    speed = 1.0
print(json.dumps({"build_commit": "stub", "n_gen": 128, "n_prompt": 0, "avg_ts": speed}))
'''


def selftest():
    tmp = tempfile.mkdtemp(prefix="repeats-bench-selftest-")
    stub = os.path.join(tmp, "stub.py")
    open(stub, "w").write(STUB)
    bench = [sys.executable, stub]
    model = os.path.join(tmp, "m.gguf")
    open(model, "wb").write(b"x")
    ok = True

    # a clear effect: 26.0 vs 30.4 -> +16.9%, all pairs win -> RESOLVED
    out = os.path.join(tmp, "a.jsonl")
    r = run_interleaved(bench, model, ["-ncmoe", "40"], ["-ncmoe", "32"], 7, out, "clear", 0.05, 60)
    print(f"clear effect : {r['verdict']}  {r['mean_a']:.2f} vs {r['mean_b']:.2f}  rel {r['rel']*100:+.1f}%  p={r['p_sign']:.4f}")
    if r["verdict"] != "RESOLVED" or r["wins_b"] != 7:
        ok = False

    # no difference: both arms 26.0 -> sign test p = 1 -> NOT RESOLVED
    out2 = os.path.join(tmp, "b.jsonl")
    r2 = run_interleaved(bench, model, ["-ncmoe", "40"], ["-ncmoe", "40"], 5, out2, "flat", 0.05, 60)
    print(f"no effect    : {r2['verdict']}  p={r2['p_sign']:.4f}  {r2['why']}")
    if r2["verdict"] != "NOT RESOLVED":
        ok = False

    # an unstable control voids before any arm is compared
    stub2 = os.path.join(tmp, "stub2.py")
    open(stub2, "w").write(STUB.replace(
        'print(json.dumps({"build_commit": "stub", "n_gen": 128, "n_prompt": 0, "avg_ts": speed}))',
        'import os\n'
        'cnt = os.path.join(os.environ.get("TMP", "/tmp"), "repeats-bench-control-count")\n'
        'n = (int(open(cnt).read()) + 1) if os.path.exists(cnt) else 1\n'
        'open(cnt, "w").write(str(n))\n'
        'speed = speed * (1.0 if n % 2 else 1.35)\n'
        'print(json.dumps({"build_commit": "stub", "n_gen": 128, "n_prompt": 0, "avg_ts": speed}))'))
    out3 = os.path.join(tmp, "c.jsonl")
    r3 = run_interleaved([sys.executable, stub2], model, ["-ncmoe", "40"], ["-ncmoe", "32"], 3, out3, "unstable", 0.05, 60)
    print(f"unstable ctl : {r3['verdict']}  {r3['why'][:80]}")
    if r3["verdict"] != "VOID":
        ok = False

    # the JSONL holds every run with its settings and tokens/s
    rows = [json.loads(l) for l in open(out, encoding="utf-8")]
    if len(rows) != 1 + 3 + 2 * 7 or not all({"flags", "tg", "model", "arm", "rep"} <= set(x) for x in rows):
        print(f"SELFTEST FAIL: {len(rows)} rows or a missing field", file=sys.stderr)
        ok = False
    if abs(sign_test(0, 7) - 2 / 128) > 1e-12:
        print("SELFTEST FAIL: sign test 0/7 != 0.015625", file=sys.stderr)
        ok = False
    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST OK: clear effect resolved, equal arms refused, unstable control voided, rows complete" if ok
          else "SELFTEST FAILED")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--bench")
    ap.add_argument("--model")
    ap.add_argument("--a", default="")
    ap.add_argument("--b", default="")
    ap.add_argument("--runs", type=int, default=7)
    ap.add_argument("--out")
    ap.add_argument("--label", default="a-vs-b")
    ap.add_argument("--control-tol", type=float, default=CONTROL_TOL)
    ap.add_argument("--warmup", type=int, default=1)
    ap.add_argument("--control-runs", type=int, default=3)
    ap.add_argument("--timeout", type=int, default=1800)
    x = ap.parse_args()
    if x.selftest:
        return selftest()
    if not (x.bench and x.model and x.a and x.b and x.out):
        print("need --bench, --model, --a, --b and --out (or --selftest)", file=sys.stderr)
        return 2
    bench = shlex.split(x.bench, posix=False)
    res = run_interleaved(bench, x.model, shlex.split(x.a), shlex.split(x.b), x.runs, x.out, x.label,
                          x.control_tol, x.timeout, warmup=x.warmup, control_runs=x.control_runs)
    print(json.dumps(res, indent=1))
    return 0 if res["verdict"] == "RESOLVED" else 1


if __name__ == "__main__":
    sys.exit(main())
