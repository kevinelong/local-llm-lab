#!/usr/bin/env python3
"""Probes for llama.cpp #36555/#36556 (cross-slot CPU-MoE logprobs) and the
operator -n ceiling part of #36447 on the staged b13876 build.

Server shape required: llama-server b13876, Qwen4-35B-A3B-Q4_K_M (qwen4exp,
256 experts, top-8, Q4_K expert blocks), --cpu-moe -np 2 -n 8.

Writes results/b13876/raw/probes/crossslot-summary.json and raw JSON records.
"""
import json
import os
import threading
import time
import urllib.error
import urllib.request

BASE = os.environ.get("PROBE_BASE", "http://127.0.0.1:8382")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "probes")
os.makedirs(OUT, exist_ok=True)


def post(path, body, timeout=300):
    req = urllib.request.Request(
        BASE + path,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            data = r.read().decode("utf-8", "replace")
            return r.status, data, time.time() - t0
    except urllib.error.HTTPError as e:
        data = e.read().decode("utf-8", "replace")
        return e.code, data, time.time() - t0


def tokenize(text):
    status, body, _ = post("/tokenize", {"content": text, "add_special": False})
    if status != 200:
        raise RuntimeError("tokenize failed %s %s" % (status, body[:200]))
    return json.loads(body)["tokens"]


def make_prompt(seed, target_tokens):
    words = ("alpha bravo charlie delta echo foxtrot golf hotel india juliet kilo lima "
             "mike november oscar papa quebec romeo sierra tango uniform victor whiskey "
             "xray yankee zulu").split()
    parts = ["Report %d:" % seed]
    n = 0
    while True:
        sentence = ("Item %d-%d notes %s around %s and %s before %s.%s"
                    % (seed, n, words[(n * 7 + seed) % 26], words[(n * 3 + seed * 2) % 26],
                       words[(n * 5 + seed * 3) % 26], words[(n * 11 + seed) % 26],
                       "\n" if n % 4 == 3 else " "))
        parts.append(sentence)
        cand = " ".join(parts[:1]) + "\n" + "".join(parts[1:])
        toks = tokenize(cand)
        if len(toks) >= target_tokens:
            # drop trailing words to get close
            return cand, len(toks)
        n += 1
        if n > 400:
            raise RuntimeError("prompt grew past limit")


summary = {"base": BASE, "model": "Qwen4-35B-A3B-Q4_K_M", "server_args": "--cpu-moe -np 2 -n 8 -c 4096",
           "ceiling": {}, "crossslot": {}}

# ---------------- #36447 operator -n 8 ceiling ----------------
prompt_list = "List the integers 1 through 30 separated by spaces."
for key, extra in (
    ("max_tokens_24_only", {"max_tokens": 24}),
    ("max_tokens_4_plus_n_predict_24", {"max_tokens": 4, "n_predict": 24}),
    ("no_limit_param", {}),
):
    req = {"messages": [{"role": "user", "content": prompt_list}], "temperature": 0,
           "chat_template_kwargs": {"enable_thinking": False}}
    req.update(extra)
    status, body, dt = post("/v1/chat/completions", req)
    with open(os.path.join(OUT, "36447-ceiling-%s.json" % key), "w", encoding="utf-8") as f:
        f.write(body)
    rec = {"status": status, "wall_s": round(dt, 2)}
    if status == 200:
        d = json.loads(body)
        rec["completion_tokens"] = d["usage"]["completion_tokens"]
        rec["finish_reason"] = d["choices"][0].get("finish_reason")
        rec["content_len"] = len(d["choices"][0]["message"].get("content") or "")
    else:
        rec["body"] = body[:300]
    summary["ceiling"][key] = rec

# ---------------- #36555/#36556 cross-slot CPU-MoE logprobs ----------------
def completion(prompt, slot, n_predict=1, cache_prompt=False, logprobs=1):
    body = {"prompt": prompt, "n_predict": n_predict, "temperature": 0,
            "logprobs": logprobs, "id_slot": slot, "cache_prompt": cache_prompt}
    return post("/completion", body)


def first_token(raw):
    d = json.loads(raw)
    probs = d.get("completion_probabilities") or []
    if not probs:
        return {"error": "no completion_probabilities", "keys": list(d.keys())}
    p0 = probs[0]
    return {
        "id": p0.get("id"),
        "token": p0.get("token"),
        "logprob": p0.get("logprob"),
        "top": [(t.get("id"), t.get("logprob")) for t in (p0.get("top_logprobs") or [])],
        "tokens_cached": d.get("tokens_cached"),
        "prompt_tokens": d.get("tokens_evaluated"),
    }


def pair_run(prompt_a, prompt_b, out_prefix):
    results = {}

    def run_a():
        results["a"] = completion(prompt_a, 0)

    def run_b():
        results["b"] = completion(prompt_b, 1)

    ta = threading.Thread(target=run_a)
    tb = threading.Thread(target=run_b)
    barrier = threading.Barrier(2)

    def run_a2():
        barrier.wait()
        run_a()

    def run_b2():
        barrier.wait()
        run_b()

    ta = threading.Thread(target=run_a2)
    tb = threading.Thread(target=run_b2)
    ta.start()
    tb.start()
    ta.join()
    tb.join()
    with open(os.path.join(OUT, out_prefix + ".json"), "w", encoding="utf-8") as f:
        json.dump({"a_status": results["a"][0], "a_body": results["a"][1],
                   "b_status": results["b"][0], "b_body": results["b"][1]}, f)
    return results


# Build prompts of several lengths around the 256-expert x top-8 tiled threshold
# (rows per expert ~ tokens * 8 / 256 = tokens / 32; 8 rows at ~256 tokens combined).
lengths = [96, 128, 160, 192]
prompts = {}
for L in lengths:
    for seed in (1, 2):
        p, n = make_prompt(seed * 100 + L, L)
        prompts[(L, seed)] = p

# Solo determinism check first (same prompt twice on slot 0)
pa = prompts[(96, 1)]
s1 = completion(pa, 0)
s2 = completion(pa, 0)
summary["crossslot"]["solo_repeat"] = {
    "a_tokens": len(tokenize(pa)),
    "run1": first_token(s1[1]),
    "run2": first_token(s2[1]),
}

pairs_out = []
for L in lengths:
    pa = prompts[(L, 1)]
    pb = prompts[(L, 2)]
    solo_a = completion(pa, 0)
    solo_b = completion(pb, 1)
    rec = {
        "length_target": L,
        "a_tokens": len(tokenize(pa)),
        "b_tokens": len(tokenize(pb)),
        "a_solo": first_token(solo_a[1]),
        "b_solo": first_token(solo_b[1]),
    }
    # pair 1: A on slot 0 concurrently with B on slot 1
    pr = pair_run(pa, pb, "crossslot-L%d-ab" % L)
    rec["a_paired_status"] = pr["a"][0]
    rec["a_paired"] = first_token(pr["a"][1])
    rec["b_paired_status"] = pr["b"][0]
    rec["b_paired"] = first_token(pr["b"][1])
    rec["a_changed_lp"] = rec["a_paired"].get("logprob") != rec["a_solo"].get("logprob")
    rec["a_changed_token"] = rec["a_paired"].get("id") != rec["a_solo"].get("id")
    rec["b_changed_lp"] = rec["b_paired"].get("logprob") != rec["b_solo"].get("logprob")
    pairs_out.append(rec)
    print(json.dumps(rec)[:600])

    # pair 2: A on slot 0 concurrently with A on slot 1 (doubles rows per expert)
    solo_a2 = completion(pa, 0)
    pr2 = pair_run(pa, pa, "crossslot-L%d-aa" % L)
    rec2 = {
        "length_target": L,
        "a_tokens": rec["a_tokens"],
        "a_solo": first_token(solo_a2[1]),
        "a_paired": first_token(pr2["a"][1]),
        "a_paired_status": pr2["a"][0],
    }
    rec2["a_changed_lp"] = rec2["a_paired"].get("logprob") != rec2["a_solo"].get("logprob")
    rec2["a_changed_token"] = rec2["a_paired"].get("id") != rec2["a_solo"].get("id")
    pairs_out.append(rec2)
    print(json.dumps(rec2)[:600])

summary["crossslot"]["pairs"] = pairs_out
changed = sum(1 for r in pairs_out if r.get("a_changed_lp"))
summary["crossslot"]["pairs_tested"] = len(pairs_out)
summary["crossslot"]["pairs_a_changed"] = changed

with open(os.path.join(OUT, "crossslot-summary.json"), "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=1)
print("SUMMARY", json.dumps({"ceiling": summary["ceiling"],
                             "solo_repeat": summary["crossslot"]["solo_repeat"],
                             "pairs_tested": len(pairs_out), "pairs_a_changed": changed}, indent=1))
