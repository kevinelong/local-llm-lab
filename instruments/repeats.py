#!/usr/bin/env python3
"""repeats.py - the repeat protocol, as a script instead of a paragraph.

What went wrong without it: the 2026-10-09 knowledge A/B used one run per arm and a paired McNemar against
a 1.33-point SE, both written in prose, so neither could be re-run; on 2026-12-04 f16 at temperature 0 with a
pinned seed produced two different fact lists against itself on 16 CPU threads. One run is not a sample.

The protocol this tool runs:
  1. N runs at threads=1. A settings block naming any other thread count is refused by name (see Settings.check).
  2. One JSONL line per request, flushed immediately, carrying the whole settings block, the seed sent, the model
     the server says it served, the answer and the grading. Nothing is averaged into a summary that loses its rows.
  3. A self-flip check: arm A run twice. Any disagreement on the same prompt means the instrument is not
     deterministic on this substrate, and the comparison is VOID - not averaged, not "noise tolerated".
  4. The paired statistics: b/c discordant counts, exact two-sided McNemar, paired and unpaired SE, and a
     three-way verdict RESOLVED / NOT RESOLVED / VOID.

Usage
  python instruments/repeats.py --selftest
  python instruments/repeats.py --url http://127.0.0.1:8080 --settings "threads=1,ncmoe=32,ctx=4096,kv=f16" \
      --prompts prompts.jsonl --n 5 --out results/repeats-<date>.jsonl

The prompts file is JSONL: {"id": "...", "prompt": "...", "expect": "..."} where expect is matched by the
default grader (case-insensitive substring). The real mode talks to a llama.cpp server's /completion endpoint;
the selftest stubs the responder so the statistics and the void rule are proven without a model.
"""
import argparse
import datetime as dt
import json
import math
import os
import random
import sys
import urllib.request

ALPHA = 0.05
Z = 1.959963984540054


# ---------------------------------------------------------------- settings

def parse_settings(text):
    """threads=1,ncmoe=32,ctx=4096,kv=f16 -> dict. Values stay strings except a numeric-looking value."""
    out = {}
    for part in (text or "").split(","):
        part = part.strip()
        if not part:
            continue
        if "=" not in part:
            raise SystemExit(f"settings item {part!r} is not key=value")
        k, v = part.split("=", 1)
        k, v = k.strip(), v.strip()
        try:
            out[k] = int(v) if v.lstrip("-").isdigit() else v
        except ValueError:
            out[k] = v
    return out


def check_settings(settings):
    """The protocol's one non-negotiable: one thread. Anything else is refused by NAME, not silently halved."""
    threads = settings.get("threads")
    if threads is None:
        raise SystemExit("settings must name threads=1 - a repeat protocol without the thread count is the thing it replaces")
    if str(threads) != "1":
        raise SystemExit(f"settings refused: threads={threads}. The protocol runs at threads=1; a run at threads={threads} "
                         "measures thread scheduling as much as the model")
    return settings


# ---------------------------------------------------------------- responder

class HTTPResponder:
    """A llama.cpp server's /completion, temperature 0, seed pinned, n_predict bounded."""

    def __init__(self, url, n_predict=256):
        self.url = url.rstrip("/")
        self.n_predict = n_predict
        self.model = self._model()

    def _model(self):
        try:
            with urllib.request.urlopen(self.url + "/v1/models", timeout=10) as r:
                data = json.load(r)
            return (data.get("data") or [{}])[0].get("id") or "unknown"
        except Exception:
            return "unreachable"

    def __call__(self, prompt, seed, settings):
        if isinstance(prompt, dict):  # the runner passes the prompt record; the wire wants its text
            prompt = prompt.get("prompt", "")
        body = json.dumps({
            "prompt": prompt,
            "temperature": 0.0,
            "seed": seed,
            "n_predict": self.n_predict,
            "stream": False,
            "cache_prompt": False,
        }).encode()
        req = urllib.request.Request(self.url + "/completion", data=body,
                                     headers={"Content-Type": "application/json"})
        with urllib.request.urlopen(req, timeout=600) as r:
            data = json.load(r)
        return (data.get("content") or "").strip()


class StubResponder:
    """Selftest only: a responder whose answers are right with a known probability, keyed by (arm, prompt, run).

    It also knows which prompts it gets wrong, so the b/c counts are not a coin toss - the selftest can assert the
    exact statistics, not just "it ran".
    """

    def __init__(self, wrong_a=(), wrong_b=(), flip_on_a=()):
        self.wrong_a = set(wrong_a)
        self.wrong_b = set(wrong_b)
        self.flip_on_a = set(flip_on_a)

    def __call__(self, prompt, seed, settings, arm="A", run=0):
        pid = prompt["id"]
        if arm == "A" and pid in self.flip_on_a and run % 2 == 1:
            return "flipped answer"
        wrong = self.wrong_a if arm == "A" else self.wrong_b
        return "wrong answer" if pid in wrong else prompt["expect"]


# ---------------------------------------------------------------- grading

def default_grader(prompt, answer):
    expect = prompt.get("expect")
    if expect is None:
        return None
    return str(expect).strip().lower() in str(answer).strip().lower()


def grade(prompt, answer):
    return default_grader(prompt, str(answer))


# ---------------------------------------------------------------- statistics

def exact_mcnemar(b, c):
    """Two-sided exact McNemar: 2 * P(X <= min(b,c)) for X ~ Binomial(b+c, 1/2), capped at 1."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2 ** n)
    return min(1.0, 2 * tail)


def paired_stats(n, b, c):
    """d = (b-c)/n; the paired SE from the discordant counts; the unpaired SE from the two proportions."""
    d = (b - c) / n if n else 0.0
    var_paired = ((b + c) - (b - c) ** 2 / n) / (n * n) if n else 0.0
    se_paired = math.sqrt(max(0.0, var_paired))
    p1 = b / n if n else 0.0
    p2 = c / n if n else 0.0
    se_unpaired = math.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / n) if n else 0.0
    lo, hi = d - Z * se_paired, d + Z * se_paired
    return {"d": d, "se_paired": se_paired, "se_unpaired": se_unpaired, "ci95": [lo, hi]}


def verdict(n, b, c, self_flips):
    """VOID when the instrument disagrees with itself; otherwise RESOLVED / NOT RESOLVED from McNemar + the CI."""
    st = paired_stats(n, b, c)
    p = exact_mcnemar(b, c)
    if self_flips:
        label = "VOID"
        why = (f"self-flip: arm A disagreed with itself on {self_flips} of {n} prompts at temperature 0, so the "
               "comparison cannot be averaged - it must be re-run on a substrate that repeats")
    elif p < ALPHA and (st["ci95"][0] > 0 or st["ci95"][1] < 0):
        label = "RESOLVED"
        why = f"McNemar p={p:.4f} < {ALPHA} and the 95% CI on d excludes 0"
    else:
        label = "NOT RESOLVED"
        why = (f"McNemar p={p:.4f}" + (f" < {ALPHA} but the 95% CI {st['ci95'][0]:+.3f}..{st['ci95'][1]:+.3f} "
                                        "crosses 0 (paired SE wider than the effect)" if p < ALPHA else f" >= {ALPHA}"))
    return {"verdict": label, "p_exact": p, **st, "self_flips": self_flips, "why": why}


# ---------------------------------------------------------------- the run

def write_line(path, record):
    with open(path, "a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(record, sort_keys=True) + "\n")
        f.flush()
        os.fsync(f.fileno())


def run_and_count(responder, prompts, settings, n_runs, out, model=None):
    """Counts b/c from the recorded rows, so the verdict cannot disagree with the log."""
    check_settings(settings)
    rows = []
    for run in range(n_runs):
        for p in prompts:
            a1 = responder(p, 0, settings) if not isinstance(responder, StubResponder) else responder(p, 0, settings, "A", 0)
            a2 = responder(p, 0, settings) if not isinstance(responder, StubResponder) else responder(p, 0, settings, "A", 1)
            bb = responder(p, 1, settings) if not isinstance(responder, StubResponder) else responder(p, 1, settings, "B", 0)
            for arm, rep, ans in (("A", 0, a1), ("A", 1, a2), ("B", 0, bb)):
                rec = {"ts": dt.datetime.now().isoformat(timespec="milliseconds"), "run": run, "arm": arm,
                       "rep": rep, "prompt_id": p["id"], "seed_sent": 0 if arm == "A" else 1,
                       "model": model or "stub", "settings": settings, "answer": ans,
                       "correct": grade(p, ans)}
                write_line(out, rec)
                rows.append(rec)
    # per (run, prompt): A = first A answer, B = the B answer; self-flip = the two A answers differ
    n = b = c = flips = 0
    by = {}
    for r in rows:
        by.setdefault((r["run"], r["prompt_id"]), {})[(r["arm"], r["rep"])] = r
    for key, arms in by.items():
        a0, a1, bb = arms.get(("A", 0)), arms.get(("A", 1)), arms.get(("B", 0))
        if not (a0 and a1 and bb):
            continue
        n += 1
        if a0["correct"] != a1["correct"]:
            flips += 1
        if a0["correct"] and bb["correct"] is False:
            b += 1
        elif a0["correct"] is False and bb["correct"]:
            c += 1
    return {"n": n, "b": b, "c": c, "self_flips": flips}


# ---------------------------------------------------------------- selftest

def selftest():
    import tempfile
    tmp = tempfile.mkdtemp(prefix="repeats-selftest-")
    prompts = [{"id": f"p{i}", "prompt": "q", "expect": "yes"} for i in range(50)]

    # 1. settings: threads=16 is refused BY NAME, and the message names the value
    try:
        check_settings({"threads": 16})
        print("SELFTEST FAIL: threads=16 was accepted", file=sys.stderr)
        return 1
    except SystemExit as e:
        if "threads=16" not in str(e):
            print("SELFTEST FAIL: refusal does not name the setting", file=sys.stderr)
            return 1

    ok = True

    # 2. a resolved difference: A wrong on 10, B wrong on 2 -> b=2, c=10
    #    (b = A right & B wrong, c = A wrong & B right)
    resp = StubResponder(wrong_a=set(f"p{i}" for i in range(10)), wrong_b=set(f"p{i}" for i in range(10, 12)))
    out = os.path.join(tmp, "resolved.jsonl")
    counts = run_and_count(resp, prompts, {"threads": 1}, 1, out)
    v = verdict(counts["n"], counts["b"], counts["c"], counts["self_flips"])
    print(f"resolved case: b={counts['b']} c={counts['c']} p={v['p_exact']:.4f} -> {v['verdict']}")
    if v["verdict"] != "RESOLVED" or counts["b"] != 2 or counts["c"] != 10:
        ok = False

    # 3. a difference that is not resolved: b=6, c=4
    resp = StubResponder(wrong_a=set(f"p{i}" for i in range(4)), wrong_b=set(f"p{i}" for i in range(4, 10)))
    out2 = os.path.join(tmp, "flat.jsonl")
    counts = run_and_count(resp, prompts[:30], {"threads": 1}, 1, out2)
    v2 = verdict(counts["n"], counts["b"], counts["c"], counts["self_flips"])
    print(f"flat case: b={counts['b']} c={counts['c']} p={v2['p_exact']:.4f} -> {v2['verdict']}")
    if v2["verdict"] != "NOT RESOLVED" or counts["b"] != 6 or counts["c"] != 4:
        ok = False

    # 4. the self-flip rule: the same arm disagreeing with itself voids everything
    resp = StubResponder(flip_on_a={"p0"})
    out3 = os.path.join(tmp, "flip.jsonl")
    counts = run_and_count(resp, prompts, {"threads": 1}, 1, out3)
    v3 = verdict(counts["n"], counts["b"], counts["c"], counts["self_flips"])
    print(f"flip case: self_flips={counts['self_flips']} -> {v3['verdict']}")
    if v3["verdict"] != "VOID" or counts["self_flips"] != 1:
        ok = False

    # 5. the log: one line per request, flushed, with the whole settings block, seed and model
    lines = [json.loads(l) for l in open(out, encoding="utf-8")]
    if len(lines) != 3 * len(prompts):
        print(f"SELFTEST FAIL: {len(lines)} JSONL lines for {3 * len(prompts)} requests", file=sys.stderr)
        ok = False
    need = {"settings", "seed_sent", "model", "answer", "correct", "arm", "rep", "prompt_id", "run"}
    if not all(need <= set(l) for l in lines):
        print("SELFTEST FAIL: a JSONL row is missing a settings/seed/model field", file=sys.stderr)
        ok = False
    if any(l["settings"].get("threads") != 1 for l in lines):
        print("SELFTEST FAIL: a logged row does not carry threads=1", file=sys.stderr)
        ok = False

    # 6. the exact p-value on a known pair: b=0, c=5 -> 2 * (1/32) = 0.0625
    if abs(exact_mcnemar(0, 5) - 0.0625) > 1e-12:
        print("SELFTEST FAIL: exact McNemar 0/5 != 0.0625", file=sys.stderr)
        ok = False
    if abs(exact_mcnemar(4, 4) - 1.0) > 1e-12:
        print("SELFTEST FAIL: exact McNemar 4/4 != 1.0", file=sys.stderr)
        ok = False

    import shutil
    shutil.rmtree(tmp, ignore_errors=True)
    print("SELFTEST OK: refusal by name, resolved/flat/void cases, JSONL rows, exact McNemar" if ok else "SELFTEST FAILED")
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--url")
    ap.add_argument("--settings", default="threads=1")
    ap.add_argument("--prompts")
    ap.add_argument("--n", type=int, default=1, help="runs per arm")
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if not (args.url and args.prompts and args.out):
        print("need --url, --prompts and --out (or --selftest)", file=sys.stderr)
        return 2
    settings = check_settings(parse_settings(args.settings))
    prompts = [json.loads(l) for l in open(args.prompts, encoding="utf-8") if l.strip()]
    responder = HTTPResponder(args.url)
    counts = run_and_count(responder, prompts, settings, args.n, args.out, model=responder.model)
    v = verdict(counts["n"], counts["b"], counts["c"], counts["self_flips"])
    print(json.dumps({"counts": counts, **v}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
