#!/usr/bin/env python3
"""tune_flags.py - search llama.cpp flags instead of guessing them.

Why this exists: our flags are habit (-t 16, -ngl 0 or 99, KV f16) and a video claims 4.8x from tuning them.
This tool declares a grid, runs every cell with llama-bench, records all of them (not just the winner), and
writes a doc naming the baseline and the best config - both measured, both from the same engine and pack.

Usage
  python instruments/tune_flags.py --selftest
  python instruments/tune_flags.py --bench <llama-bench.exe> --model <pack.gguf> \
      --label qwen4-35b-a3b-q4km --baseline "-ngl 99 -ncmoe 40 -fa on -b 2048 -ub 512 -t 16" \
      --out docs/TUNE-qwen4-35b-a3b-q4km-<date>.md

The grid is declared in GRID below and copied into the doc before any cell runs. Gates (free physical >= 9 GiB,
commit headroom >= 8 GiB) are checked before every arm; a refusal is written where the cell would be, never
silently skipped. One inference workload: the tool is sequential by construction.

Exit 0 when every cell ran (or was refused by the gate and recorded), 2 on a bad invocation, 3 when the gate
refused the baseline.
"""
import argparse
import ctypes
import datetime as dt
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile

FREE_PHYS_FLOOR_GIB = 9.0
COMMIT_FLOOR_GIB = 8.0

# Declared before any cell runs: the baseline (our habit for this pack) and one axis at a time from it.
BASE = ["-ngl", "99", "-ncmoe", "40", "-fa", "on", "-b", "2048", "-ub", "512", "-t", "16"]
GRID = [
    ("baseline", []),
    ("offload ncmoe=24", ["-ncmoe", "24"]),
    ("offload ncmoe=32", ["-ncmoe", "32"]),
    ("flash-attn off", ["-fa", "off"]),
    ("kv q8_0", ["-ctk", "q8_0", "-ctv", "q8_0"]),
    ("batch 512", ["-b", "512"]),
    ("batch 2048 ub 128", ["-b", "2048", "-ub", "128"]),
    ("threads 8", ["-t", "8"]),
    ("threads 24", ["-t", "24"]),
    # combinations a person would actually try after the single-axis results
    ("best-of: ncmoe 32 + threads 16", ["-ncmoe", "32"]),
    ("best-of: ncmoe 32 + kv q8_0", ["-ncmoe", "32", "-ctk", "q8_0", "-ctv", "q8_0"]),
]


def mem_gib():
    class MEMSTATUS(ctypes.Structure):
        _fields_ = [
            ("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
            ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
            ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
            ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
            ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
        ]

    m = MEMSTATUS()
    m.dwLength = ctypes.sizeof(MEMSTATUS)
    ok = ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m)) if os.name == "nt" else 0
    if not ok:
        return None
    # available pagefile IS the commit headroom: commit charge = total - available
    return (m.ullAvailPhys / 2**30, m.ullAvailPageFile / 2**30)


def apply_overrides(base, extra):
    """Replace an option's value in place, or append it. Same flag twice is a llama-bench error, so replace."""
    out = list(base)
    i = 0
    while i < len(extra):
        flag = extra[i]
        if flag in out:
            j = out.index(flag)
            if i + 1 < len(extra) and not extra[i + 1].startswith("-"):
                out[j + 1] = extra[i + 1]
                i += 2
                continue
            out[j] = flag
        elif flag.startswith("-") and i + 1 < len(extra) and not extra[i + 1].startswith("-"):
            out.extend([flag, extra[i + 1]])
            i += 2
            continue
        else:
            out.append(flag)
        i += 1
    return out


def run_arm(bench_cmd, model, flags, timeout):
    cmd = list(bench_cmd) + ["-m", model, "-p", "512,0", "-n", "0,128", "-r", "3", "-o", "jsonl"] + flags
    proc = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    pp = tg = None
    build = None
    for line in proc.stdout.splitlines():
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        build = rec.get("build_commit") or build
        if rec.get("n_prompt") and not rec.get("n_gen"):
            pp = rec.get("avg_ts")
        if rec.get("n_gen") and not rec.get("n_prompt"):
            tg = rec.get("avg_ts")
    if pp is None and tg is None:
        return None, (proc.stdout[-400:] + proc.stderr[-400:]).strip() or "no bench rows"
    return {"pp": pp, "tg": tg, "build": build}, None


def fmt(v):
    return "-" if v is None else f"{v:.2f}"


def search(bench_cmd, model, label, out_path, timeout, gates=True):
    rows = []
    refused = []
    for name, extra in GRID:
        flags = apply_overrides(BASE, extra)
        if gates:
            g = mem_gib()
            if g is not None and (g[0] < FREE_PHYS_FLOOR_GIB or g[1] < COMMIT_FLOOR_GIB):
                refused.append((name, flags, f"gate: free phys {g[0]:.1f} GiB, commit free {g[1]:.1f} GiB"))
                print(f"REFUSED {name}: gate {g}", flush=True)
                continue
        print(f"== {name}: {' '.join(flags)}", flush=True)
        res, err = run_arm(bench_cmd, model, flags, timeout)
        if res is None:
            rows.append({"name": name, "flags": flags, "pp": None, "tg": None, "error": err})
            print(f"   ERROR {err[:200]}", flush=True)
            continue
        rows.append({"name": name, "flags": flags, "pp": res["pp"], "tg": res["tg"], "error": None})
        print(f"   pp={fmt(res['pp'])} tg={fmt(res['tg'])}", flush=True)

    best = max((r for r in rows if r["tg"] is not None), key=lambda r: r["tg"], default=None)
    base = next((r for r in rows if r["name"] == "baseline"), None)
    ratio = (best["tg"] / base["tg"]) if best and base and base["tg"] else None
    build = next((r for r in rows if r["tg"] is not None), {}).get("build") if rows else None
    return {"rows": rows, "refused": refused, "best": best, "baseline": base, "ratio": ratio, "build": build}


def write_doc(path, label, model, model_sha, result, bench_cmd):
    best, base, rows = result["best"], result["baseline"], result["rows"]
    lines = []
    lines.append(f"# TUNE {label} - flags searched, not guessed\n")
    lines.append(f"Measured **{dt.date.today().isoformat()}** with `{' '.join(bench_cmd)}`, one inference workload at a time.")
    lines.append(f"Model: `{model}`" + (f" (sha256 `{model_sha[:16]}…`)" if model_sha else "") + f", engine build `{result['build'] or '?'}`.")
    lines.append(f"Gates before every arm: free physical >= {FREE_PHYS_FLOOR_GIB:g} GiB, commit headroom >= {COMMIT_FLOOR_GIB:g} GiB.\n")
    lines.append("## The grid, declared before the run\n")
    lines.append("Baseline (our habit for this pack): `" + " ".join(BASE) + "`\n")
    lines.append("| cell | flags | pp512 tok/s | tg128 tok/s |")
    lines.append("|---|---|---:|---:|")
    for r in rows:
        if r.get("error"):
            lines.append(f"| {r['name']} | `{' '.join(r['flags'])}` | error | error |")
        else:
            lines.append(f"| {r['name']} | `{' '.join(r['flags'])}` | {fmt(r['pp'])} | {fmt(r['tg'])} |")
    for name, flags, why in result["refused"]:
        lines.append(f"| {name} | `{' '.join(flags)}` | refused | refused ({why}) |")
    lines.append("")
    if base and best and base["tg"]:
        lines.append("## Result\n")
        lines.append(f"- **baseline** `{' '.join(base['flags'])}`: pp {fmt(base['pp'])}, tg **{fmt(base['tg'])}** tok/s")
        lines.append(f"- **best** `{' '.join(best['flags'])}` ({best['name']}): pp {fmt(best['pp'])}, tg **{fmt(best['tg'])}** tok/s")
        lines.append(f"- ratio **{result['ratio']:.2f}x** on decode (and {fmt(best['pp'])} vs {fmt(base['pp'])} pp)")
        if result["ratio"] is not None and result["ratio"] < 1.2:
            lines.append("- **No 4.8x here**: with one pack on one card the flag spread is what the table says; a large "
                         "gain would need a different axis (a new kernel, a different quant, or a different engine).")
        else:
            lines.append("- A gain this large is worth a confirmation run of baseline and best in both orders before it is quoted.")
    lines.append("\nEvery cell above is recorded, including the ones that lost. Re-run with the same command to reproduce.")
    os.makedirs(os.path.dirname(os.path.abspath(path)) or ".", exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    return path


STUB = r'''
import json, sys
a = sys.argv[1:]
def val(flag, default):
    return a[a.index(flag)+1] if flag in a else default
# known best: ncmoe 32, fa on, kv f16, b 2048, ub 512, t 16
speed = 10.0
speed += 8.0 if val("-ncmoe", "40") == "32" else 0.0
speed -= 4.0 if val("-fa", "on") == "off" else 0.0
speed -= 2.0 if val("-ctk", "f16") == "q8_0" else 0.0
speed -= 1.5 if val("-t", "16") != "16" else 0.0
for n_prompt, n_gen, ts in ((512, 0, speed * 10), (0, 128, speed)):
    print(json.dumps({"build_commit": "stub", "n_prompt": n_prompt, "n_gen": n_gen, "avg_ts": ts}))
'''


def selftest():
    tmp = tempfile.mkdtemp(prefix="tune-flags-selftest-")
    stub = os.path.join(tmp, "stub_bench.py")
    with open(stub, "w", encoding="utf-8") as f:
        f.write(STUB)
    bench = [sys.executable, stub]
    model = os.path.join(tmp, "stub.gguf")
    open(model, "wb").write(b"stub")
    res = search(bench, model, "selftest", os.path.join(tmp, "out.md"), 30, gates=False)
    ok = True
    if not res["best"] or "32" not in res["best"]["flags"]:
        print("SELFTEST FAIL: did not find the known best (ncmoe 32)", file=sys.stderr)
        ok = False
    if res["best"] and abs(res["best"]["tg"] - 18.0) > 0.01:
        print(f"SELFTEST FAIL: best tg {res['best']['tg']} != 18.0", file=sys.stderr)
        ok = False
    if not res["baseline"] or abs(res["baseline"]["tg"] - 10.0) > 0.01:
        print("SELFTEST FAIL: baseline not measured as 10.0", file=sys.stderr)
        ok = False
    doc = write_doc(os.path.join(tmp, "out.md"), "selftest", model, None, res, bench)
    text = open(doc, encoding="utf-8").read()
    if "| cell |" not in text or "ratio" not in text:
        print("SELFTEST FAIL: doc missing grid or ratio", file=sys.stderr)
        ok = False
    # a runner that fails must produce a recorded error, not a crash
    bad = os.path.join(tmp, "bad.py")
    open(bad, "w").write("import sys; sys.exit(1)")
    res2 = search([sys.executable, bad], model, "bad", os.path.join(tmp, "out2.md"), 30, gates=False)
    if not all(r.get("error") for r in res2["rows"]):
        print("SELFTEST FAIL: a failing runner was not recorded as errors", file=sys.stderr)
        ok = False
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST OK: known best found, baseline measured, failures recorded" if ok else "SELFTEST FAILED")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--bench")
    ap.add_argument("--model")
    ap.add_argument("--label", default="model")
    ap.add_argument("--out")
    ap.add_argument("--timeout", type=int, default=1800)
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not (args.bench and args.model and args.out):
        print("need --bench, --model and --out (or --selftest)", file=sys.stderr)
        return 2
    bench_cmd = shlex.split(args.bench, posix=False)
    if len(bench_cmd) == 1 and os.path.exists(bench_cmd[0]):
        bench_cmd = [bench_cmd[0]]
    model_sha = None
    res = search(bench_cmd, args.model, args.label, args.out, args.timeout)
    if res["baseline"] is None and res["refused"]:
        print("baseline refused by the memory gate; wrote the gate numbers", file=sys.stderr)
        write_doc(args.out, args.label, args.model, model_sha, res, bench_cmd)
        return 3
    write_doc(args.out, args.label, args.model, model_sha, res, bench_cmd)
    print("wrote", args.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
