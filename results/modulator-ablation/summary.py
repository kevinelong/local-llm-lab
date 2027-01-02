#!/usr/bin/env python3
"""Build results/modulator-ablation.json from results/modulator-ablation/runs.jsonl."""
import json
import math
import os
import statistics
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RUNS = Path(__file__).with_name("runs.jsonl")
OUT = ROOT / "results" / "modulator-ablation.json"
ARMS = ["plain", "modulator"]
TASKS = ["events", "ledger", "paths", "ledger2", "repo", "longctx",
         "repo2", "perf", "graph", "intervals"]


def sign_test(wins_a, wins_b):
    n = wins_a + wins_b
    if n == 0:
        return 1.0
    k = min(wins_a, wins_b)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def main():
    rows = {}
    for line in open(RUNS, encoding="utf-8"):
        line = line.strip()
        if not line:
            continue
        r = json.loads(line)
        rows[(r["task"], r["arm"])] = r
    paired = []
    for t in TASKS:
        a = rows.get((t, "plain"))
        b = rows.get((t, "modulator"))
        if not a or not b:
            print("missing", t, bool(a), bool(b))
            continue
        paired.append({
            "task": t,
            "tokens": {"plain": a["tokens"], "modulator": b["tokens"]},
            "wall_s": {"plain": a["wall_s"], "modulator": b["wall_s"]},
            "verified": {"plain": a["verified"], "modulator": b["verified"]},
            "verified_with_toggles": {"plain": a["verified_with_toggles"],
                                      "modulator": b["verified_with_toggles"]},
            "checks": {"plain": [a["checks_passed"], a["checks_total"]],
                       "modulator": [b["checks_passed"], b["checks_total"]]},
            "mutation_check": {"plain": a["mutation_check_ok"],
                               "modulator": b["mutation_check_ok"]},
            "requirement_test_checklist": {
                "plain": a["requirement_test_checklist_ok"],
                "modulator": b["requirement_test_checklist_ok"]},
            "arms": {"plain": a, "modulator": b},
        })

    def agg(arm, key):
        return sum(1 for p in paired if p[key][arm])

    n = len(paired)
    tok_p = [p["tokens"]["plain"] for p in paired]
    tok_m = [p["tokens"]["modulator"] for p in paired]
    wall_p = [p["wall_s"]["plain"] for p in paired]
    wall_m = [p["wall_s"]["modulator"] for p in paired]
    wins = {"plain": 0, "modulator": 0, "tie": 0}
    for p in paired:
        vp, vm = p["verified"]["plain"], p["verified"]["modulator"]
        if vp == vm:
            wins["tie"] += 1
        elif vm:
            wins["modulator"] += 1
        else:
            wins["plain"] += 1
    total_tok_p, total_tok_m = sum(tok_p), sum(tok_m)
    total_wall_p, total_wall_m = sum(wall_p), sum(wall_m)
    aggregate = {
        "n_tasks": n,
        "verified": {"plain": agg("plain", "verified"), "modulator": agg("modulator", "verified")},
        "verified_with_toggles": {
            "plain": agg("plain", "verified_with_toggles"),
            "modulator": agg("modulator", "verified_with_toggles")},
        "mutation_check_ok": {"plain": agg("plain", "mutation_check"),
                              "modulator": agg("modulator", "mutation_check")},
        "requirement_test_checklist_ok": {
            "plain": agg("plain", "requirement_test_checklist"),
            "modulator": agg("modulator", "requirement_test_checklist")},
        "paired_wins": wins,
        "sign_test_p": round(sign_test(wins["plain"], wins["modulator"]), 4),
        "tokens": {
            "plain_total": total_tok_p, "modulator_total": total_tok_m,
            "plain_median": round(statistics.median(tok_p), 1),
            "modulator_median": round(statistics.median(tok_m), 1),
            "ratio_total": round(total_tok_m / total_tok_p, 2) if total_tok_p else None,
        },
        "wall_s": {
            "plain_total": round(total_wall_p, 1), "modulator_total": round(total_wall_m, 1),
            "plain_median": round(statistics.median(wall_p), 1),
            "modulator_median": round(statistics.median(wall_m), 1),
            "ratio_total": round(total_wall_m / total_wall_p, 2) if total_wall_p else None,
        },
        "timeouts": {
            "plain": sum(1 for p in paired if p["arms"]["plain"].get("timed_out")),
            "modulator": sum(1 for p in paired if p["arms"]["modulator"].get("timed_out"))},
    }
    data = {
        "task": "modulator-pathguide-harness-ablation",
        "date": "2027-01-02",
        "model": "Qwen3-Coder-30B-A3B-Instruct.i1-IQ4_XS (local llama.cpp b13917)",
        "model_file": "D:/models/qwen3-coder-30b/Qwen3-Coder-30B-A3B-Instruct.i1-IQ4_XS.gguf",
        "model_bytes": 16368352288,
        "engine": "llama.cpp b13917 (version 1.3.0-dev build 13917 commit 0ef1b2fa3), "
                  "-ngl 99 -ncmoe 28 -c 16384 -fa on -t 16 --jinja --metrics",
        "server": "http://127.0.0.1:8090",
        "sampling": {"temperature": 0, "context_window": 16384, "max_tokens": 8192},
        "pi_version": "1.12.0",
        "modulator": {
            "repo": "https://github.com/PathGuided/modulator",
            "commit": "80b2b6f9fece6f405a2f0c5a069dfae5305831cb",
            "commit_date": "2027-01-01 19:21:56 -0500",
            "subject": "feat(pi): promote Study 38 post-panic operator sweep and Study 39 independent-observer review audit (#1028)",
            "package": "@pathguided/modulator 0.1.0",
            "license": "Apache-2.0",
            "install": "pi install git:github.com/PathGuided/modulator",
            "installed_path": "C:/Users/kevin/.pi/agent/git/github.com/PathGuided/modulator",
        },
        "video": {
            "handle": "RepoChad",
            "video_id": "X4Fzlstd3J4",
            "published": "2027-01-02T12:02:01Z",
            "title": "Qwen 4 35B Just Got 47% Better at Coding. Same Model!",
            "claim": "42-page paper; 28 jobs x 3 tries; DeepSeek V4.1 Flash 77->~98%, "
                     "Mistral 5 Flash 80->94%, Qwen4 38->56% (hard 7->16 of 48), HY4 Flash 37->55%, "
                     "Opus 5.5 93% baseline; 1.5-3x calls; review 8/20->19/20; Postgres 26/28->28/28",
        },
        "battery": {
            "name": "frozen coding battery (events, ledger, paths, ledger2, repo, longctx, repo2, perf; "
                    "plus the older frozen graph and intervals fixtures)",
            "source": "C:/Users/kevin/ai_bench/completion-20260923-v1/source + new-items-20261007",
            "omitted": "longctx2 (wall budget; the 227 KB longctx task is the long-context arm)",
            "fixture_sha256": {
                "staged_tasks_20260922.py": "72140434cb5b2f5c511ae59883bd58db5700cf4fb1040d0bddc36f2a43e87ab7",
                "night_tasks_20260916.py": "7c1ee369ddd962bd475020d7afee41cd473e280054a5cdb1596f8c64024e2a32",
                "new_tasks_20261008.py": "83a7a3fdc93642d2bbc3c35fbda55a115608cd994d982a41a3387a6ab7f967d0",
                "new_tasks_repo.py": "27a03390b029c2706346e5931e01b0be7748077a22eb617cae871c9f5bb94b61",
                "new_tasks_repo2.py": "2e6d4a605a82d925f5e861a1cb2f7906455c2d33b644dcdbb10ac22ab59b400e",
                "new_tasks_longctx.py": "980b4cd7ecb820f83fd0ce54e4217ea65929dd4a51f9c39bc83f58ac99e78af8",
                "new_tasks_perf.py": "7fee554834cea00930861d779edccbf674305ba715ee30e69d97e1cf12192ebe",
            },
        },
        "harness_arms": [
            {"name": "plain",
             "config": "stock Pi 1.12.0 --no-extensions --no-skills --no-context-files, "
                       "tools read/edit/write/bash/grep/find/ls, toggles off",
             "toggles": {"mutation_check": False, "requirement_test_checklist": False}},
            {"name": "modulator",
             "config": "Pi 1.12.0 + -e extensions/modulator.ts + pi-skills, "
                       "--modulator-role build --modulator-spec spec.md, self-review and finish "
                       "gates active, plus the two verifier toggles delivered as an appended "
                       "system-prompt rule",
             "toggles": {"mutation_check": True, "requirement_test_checklist": True}},
        ],
        "arms": ["plain", "modulator"],
        "toggles": {
            "mutation_check": {
                "plain": False,
                "modulator": True,
                "description": "task verifier: restore the frozen starter into a scratch copy and "
                               "run the candidate's added tests and the frozen public test; ok only "
                               "when they pass on the candidate and fail on the starter (break the "
                               "code, confirm the tests fail)",
            },
            "requirement_test_checklist": {
                "plain": False,
                "modulator": True,
                "description": "task verifier: REQUIREMENTS.md in the workspace with at least three "
                               "non-empty requirement->check lines naming a test/check; in the "
                               "treatment arm it is required by an appended system-prompt rule",
            },
        },
        "token_accounting": "llama-server Prometheus counters (prompt + cached prompt + predicted) "
                            "delta per arm run, so every model call including Modulator reviews counts",
        "timeouts_s": {"default": 210, "longctx": 300},
        "modulator_mechanisms": {
            "source": "C:/Users/kevin/AppData/Local/modulator/records (unique records, treatment sessions only)",
            "environment_facts": 10,
            "edit_mismatch_opportunities": {"selected": 9, "suppressed": 5},
            "limit_command_time_changes": 70,
            "limit_test_time_changes": 23,
            "batch_calls_tells": {"selected": 35, "suppressed": 148},
            "fresh_self_review": {"selected": 2, "suppressed": 10,
                                  "isolated_review_sessions": {"graph": 1, "perf": 1}},
            "builds_stopped_at_output_limit": 8,
            "note": "8 of 10 treatment builds ended with the last reply at the 8192-token output "
                    "limit, so the fresh-session review ran on 2/10 (graph, perf); the two tasks "
                    "that reached review are also the two independent tasks where Modulator "
                    "reached 55/55 and 33/33",
        },
        "tasks": paired,
        "aggregate": aggregate,
        "verdict": "On 10 paired tasks of the frozen coding battery (one try per task), the same "
                   "model verified 2/10 under stock Pi and 3/10 under Pi+Modulator (paired wins: "
                   "2 modulator, 1 plain, 7 ties; sign-test p=1.0). Total hidden checks 660/669 vs "
                   "646/669 (+14). Modulator cost 2.22x the tokens and 1.39x the wall time, inside "
                   "the video's 1.5-3x token claim but nowhere near its 12-21 point lift. With the "
                   "two verifier toggles on in the treatment arm, verified_with_toggles is 0/10 "
                   "(mutation_check 7/10 both arms; requirement_test_checklist 1/10 treatment, "
                   "0/10 plain). The video's direction shows on checks and on graph (10->55/55) "
                   "and intervals (60/61->61/61), with one regression (repo 78/78->75/78); the "
                   "sample cannot separate a harness effect from run-to-run variance.",
    }
    OUT.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(aggregate, indent=1))


if __name__ == "__main__":
    main()
