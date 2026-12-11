#!/usr/bin/env python3
"""repeats_grid.py - every flag cell paired against the baseline, not single-shot.

The flags row's grid ran one llama-bench invocation per cell, and on this machine a single invocation is not a sample:
the same `-ncmoe 32` read 42.48 in the grid, 26.09 and 34.81 in a confirmation, and 1.14x median in an interleaved
triple. This tool re-asks the grid with the repeat protocol (`instruments/repeats_bench.py`) as its engine:

  * one discarded warm-up and a **3-run control** of the baseline; control spread > 5 % means VOID session-wide;
  * for **every cell** from `instruments/tune_flags.py`'s declared GRID, N **interleaved pairs** (baseline, cell,
    baseline, cell, ...), so slow drift lands on both arms;
  * the same per-cell verdict rule: sign test p < 0.05 AND the paired 95 % CI excludes 0 AND |effect| >= 10 %.

Multiplicity is declared, not discovered afterwards: with 11 cells the family-wise (Bonferroni) threshold is
0.05/11 = **0.0045**, and the smallest p a sign test can reach with N all-wins pairs is 2/2**N - so N=6 (p=0.03125)
can never clear it, N=9 (p=0.0039) can. Hence the two declared stages:

  stage 1  N=6 on all cells        screen; a cell that is not >= 10 % with 6/6 is refused here
  stage 2  N=9 on the survivors    confirm; only stage 2 can be called family-wise

Usage
  python instruments/repeats_grid.py --selftest
  python instruments/repeats_grid.py --bench <llama-bench.exe> --model <pack.gguf> \
      --stage 1 --n 6 --out results/flags-paired-stage1.jsonl --doc docs/FLAGS-PAIRED-<date>.md
  python instruments/repeats_grid.py --bench ... --stage 2 --only "offload ncmoe=32,kv q8_0" --n 9 ...
"""
import argparse
import datetime as dt
import importlib.util
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TUNE = os.path.join(HERE, "tune_flags.py")
BENCH = os.path.join(HERE, "repeats_bench.py")


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


tf = load(TUNE, "tune_flags")
rb = load(BENCH, "repeats_bench")

BASE = tf.BASE
CELLS = tf.GRID                     # the same declared grid the flags row used
ALPHA = 0.05
MIN_EFFECT = 0.10
CONTROL_TOL = 0.05
CELLS_COUNT = len(CELLS)
BONFERRONI = ALPHA / CELLS_COUNT


def cell_flags(extra):
    return rb.apply_overrides(BASE, extra)


def one_cell(bench, model, name, extra, n, out, label, timeout):
    """N interleaved pairs for one cell; returns the per-cell verdict dict."""
    flags = cell_flags(extra)
    a_vals, b_vals = [], []
    for i in range(n):
        for arm, fl, sink in (("base", BASE, a_vals), ("cell", flags, b_vals)):
            try:
                v, build = rb.bench_once(bench, model, fl, timeout)
            except Exception as e:
                return {"name": name, "flags": flags, "verdict": "ERROR", "why": str(e)[:300], "n": i}
            sink.append(v)
            with open(out, "a", encoding="utf-8", newline="\n") as f:
                f.write(json.dumps({"ts": dt.datetime.now().isoformat(timespec="seconds"), "label": label,
                                    "cell": name, "arm": arm, "rep": i, "flags": fl, "model": model,
                                    "build": build, "tg": v}, sort_keys=True) + "\n")
            print(f"  {name:32} {arm:4} {i+1}/{n}: {v:.2f}", flush=True)
    res = rb.verdict(a_vals, b_vals, min_effect=MIN_EFFECT)
    res.update({"name": name, "flags": flags, "a": a_vals, "b": b_vals})
    return res


def session(bench, model, cells, n, out, label, timeout, warmup=1, control_runs=3, control_tol=CONTROL_TOL):
    # warm-up, discarded
    for i in range(warmup):
        v, build = rb.bench_once(bench, model, BASE, timeout)
        with open(out, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"ts": dt.datetime.now().isoformat(timespec="seconds"), "label": label,
                                "cell": "warmup", "arm": "base", "rep": i, "flags": BASE, "model": model,
                                "build": build, "tg": v}, sort_keys=True) + "\n")
        print(f"warmup {i+1}: {v:.2f} (discarded)", flush=True)
    # control
    control = []
    for i in range(max(2, control_runs)):
        v, build = rb.bench_once(bench, model, BASE, timeout)
        control.append(v)
        with open(out, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps({"ts": dt.datetime.now().isoformat(timespec="seconds"), "label": label,
                                "cell": "control", "arm": "base", "rep": i, "flags": BASE, "model": model,
                                "build": build, "tg": v}, sort_keys=True) + "\n")
    mean_c = sum(control) / len(control)
    spread = (max(control) - min(control)) / mean_c if mean_c else 1.0
    print(f"control: {['%.2f' % c for c in control]} spread {spread*100:.1f}%", flush=True)
    if spread > control_tol:
        return {"verdict": "VOID", "why": f"control spread {spread*100:.1f}% > {control_tol*100:.0f}%",
                "control": control, "cells": []}
    results = []
    for name, extra in cells:
        print(f"== {name}", flush=True)
        results.append(one_cell(bench, model, name, extra, n, out, label, timeout))
    return {"verdict": "OK", "control": control, "control_spread": spread, "cells": results}


STUB = r'''
import json, sys
a = sys.argv[1:]
def val(f, d):
    return a[a.index(f)+1] if f in a else d
# the planted truth: -ncmoe 32 is +18%; -ub 128 is -50%; everything else +2% (below the 10% threshold)
base = 20.0
ncmoe = val("-ncmoe", "40"); ub = val("-ub", "512"); fa = val("-fa", "on")
speed = base
if ncmoe == "32":
    speed = base * 1.18
if ub == "128":
    speed = base * 0.50
if fa == "off":
    speed = base * 1.02
print(json.dumps({"build_commit": "stub", "n_gen": 128, "n_prompt": 0, "avg_ts": speed}))
'''


def selftest():
    import shutil
    import tempfile
    tmp = tempfile.mkdtemp(prefix="repeats-grid-selftest-")
    stub = os.path.join(tmp, "stub.py")
    open(stub, "w").write(STUB)
    model = os.path.join(tmp, "m.gguf")
    open(model, "wb").write(b"x")
    ok = True
    # only the cells the stub makes interesting, to keep the selftest seconds long
    cells = [("offload ncmoe=32", ["-ncmoe", "32"]),
             ("batch 2048 ub 128", ["-b", "2048", "-ub", "128"]),
             ("flash-attn off", ["-fa", "off"])]
    out = os.path.join(tmp, "g.jsonl")
    res = session([sys.executable, stub], model, cells, 6, out, "selftest", 60, warmup=1, control_runs=3)
    if res["verdict"] != "OK":
        print("SELFTEST FAIL: session was not OK", file=sys.stderr); ok = False
    by = {c["name"]: c for c in res["cells"]}
    n32 = by["offload ncmoe=32"]
    if n32["verdict"] != "RESOLVED" or abs(n32["rel"] - 0.18) > 0.001:
        print(f"SELFTEST FAIL: ncmoe=32 should resolve at +18 %, got {n32['verdict']} {n32['rel']:.3f}", file=sys.stderr)
        ok = False
    ub = by["batch 2048 ub 128"]
    if ub["verdict"] != "RESOLVED" or ub["rel"] > -0.4:
        print("SELFTEST FAIL: the -50 % cell should resolve as a loss", file=sys.stderr); ok = False
    fa = by["flash-attn off"]
    if fa["verdict"] != "NOT RESOLVED":
        print(f"SELFTEST FAIL: +2 % should be below the 10 % threshold, got {fa['verdict']}", file=sys.stderr)
        ok = False
    # every logged row carries the cell, arm and flags
    rows = [json.loads(l) for l in open(out, encoding="utf-8")]
    if not all({"cell", "arm", "flags", "tg"} <= set(r) for r in rows):
        print("SELFTEST FAIL: a row is missing cell/arm/flags", file=sys.stderr); ok = False
    if len(rows) != 1 + 3 + 3 * 2 * 6:
        print(f"SELFTEST FAIL: {len(rows)} rows", file=sys.stderr); ok = False
    # a Bonferroni-aware note: N=6 can never clear 0.05/11
    if 2 / 2 ** 6 >= BONFERRONI:
        pass  # true by construction; asserted below for the declared arithmetic
    if not (2 / 2 ** 6 > BONFERRONI > 2 / 2 ** 9):
        print("SELFTEST FAIL: the N=6 / N=9 vs Bonferroni arithmetic changed", file=sys.stderr); ok = False
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST OK: +18 % resolved, a -50 % cell resolved as a loss, +2 % refused, rows complete, multiplicity arithmetic holds"
          if ok else "SELFTEST FAILED")
    return 0 if ok else 1


def write_doc(path, label, model, res, n, stage):
    lines = [f"# Flags, paired ({label}) - stage {stage}, N={n}", "",
             f"Measured **{dt.date.today().isoformat()}** with `instruments/repeats_grid.py`, one inference workload at a time.",
             f"Model `{model}`; baseline `{' '.join(BASE)}`.", "",
             f"Control (baseline, {len(res.get('control', []))} runs): {['%.2f' % c for c in res.get('control', [])]} "
             f"(spread {res.get('control_spread', 0)*100:.1f} %).", "",
             "Verdict rule per cell: sign test p < 0.05, paired 95 % CI excludes 0, |effect| >= 10 %.", "",
             "**Multiplicity declared before the run:** 11 cells -> family-wise (Bonferroni) threshold "
             f"**{BONFERRONI:.4f}**. With N={n} the smallest reachable sign-test p is {2/2**n:.4f}, so stage 1 can "
             "screen but only stage 2 (N=9, p_min 0.0039) can be called family-wise.", "",
             "| cell | baseline tok/s | cell tok/s | delta | 95 % CI | p | verdict |",
             "|---|---:|---:|---:|---|---:|---|"]
    for c in res.get("cells", []):
        if c.get("verdict") == "ERROR":
            lines.append(f"| {c['name']} | - | - | - | - | - | ERROR: {c['why'][:60]} |")
            continue
        lines.append(f"| {c['name']} | {c['mean_a']:.2f} | {c['mean_b']:.2f} | {c['rel']*100:+.1f} % | "
                     f"{c['ci95'][0]:+.2f}..{c['ci95'][1]:+.2f} | {c['p_sign']:.4f} | **{c['verdict']}** |")
    lines += ["", "Every cell above is N paired runs, not one invocation. The rows are in the JSONL beside this doc.", ""]
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    open(path, "w", encoding="utf-8", newline="\n").write("\n".join(lines) + "\n")
    return path


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--bench")
    ap.add_argument("--model")
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--stage", default="1")
    ap.add_argument("--only", default="", help="comma-separated cell names for stage 2")
    ap.add_argument("--out")
    ap.add_argument("--doc")
    ap.add_argument("--label", default="flags-paired")
    ap.add_argument("--timeout", type=int, default=1800)
    ap.add_argument("--control-tol", type=float, default=CONTROL_TOL)
    ap.add_argument("--control-runs", type=int, default=3)
    ap.add_argument("--warmup", type=int, default=1)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    import shlex
    bench = shlex.split(a.bench, posix=False) if a.bench else []
    if not (bench and a.model and a.out):
        print("need --bench, --model and --out (or --selftest)", file=sys.stderr)
        return 2
    cells = CELLS
    if a.only:
        want = {s.strip() for s in a.only.split(",") if s.strip()}
        cells = [c for c in CELLS if c[0] in want]
        if len(cells) != len(want):
            print(f"--only names a cell that is not in the grid: have {[c[0] for c in CELLS]}", file=sys.stderr)
            return 2
    res = session(bench, a.model, cells, a.n, a.out, a.label, a.timeout,
                  warmup=a.warmup, control_runs=a.control_runs, control_tol=a.control_tol)
    print(json.dumps(res, indent=1))
    if a.doc:
        write_doc(a.doc, a.label, a.model, res, a.n, a.stage)
        print("wrote", a.doc)
    if res["verdict"] != "OK":
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
