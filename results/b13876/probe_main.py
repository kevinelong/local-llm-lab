#!/usr/bin/env python3
"""HTTP probes against the staged llama.cpp b13876 llama-server (Qwen4-35B-A3B-Q4_K_M).

Covers llama.cpp #36476, #36481, #36442, #36447, #36597 and the streaming tool-call
chunk-boundary class (#21255) on the b13876 build. Writes raw responses under
results/b13876/raw/probes/ and a compact summary to results/b13876/raw/probes/main-summary.json.
"""
import json
import os
import sys
import time
import urllib.error
import urllib.request

BASE = os.environ.get("PROBE_BASE", "http://127.0.0.1:8382")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "raw", "probes")
os.makedirs(OUT, exist_ok=True)


def post(path, body, timeout=240, raw=False):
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


def save(name, status, body, dt):
    ext = "txt" if name.endswith("sse") else "json"
    p = os.path.join(OUT, name + "." + ext)
    with open(p, "w", encoding="utf-8") as f:
        f.write(body)
    return {"file": os.path.relpath(p, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))),
            "status": status, "wall_s": round(dt, 2)}


def jload(path):
    return json.load(open(path, encoding="utf-8"))


summary = {"base": BASE, "model": "Qwen4-35B-A3B-Q4_K_M", "probes": {}}

props = jload(os.path.join(OUT, "props-qwen4.json"))
summary["build_info"] = props.get("build_info")
summary["eos_token"] = props.get("eos_token")
summary["chat_template_caps"] = props.get("chat_template_caps")

EOS_ID = 248046  # <|im_end|>, /tokenize returned {"tokens":[248046]}

# ---------- #36481: LLGuidance request on a non-LLGuidance build ----------
status, body, dt = post("/v1/chat/completions", {
    "messages": [{"role": "user", "content": "Say hi."}],
    "temperature": 0, "max_tokens": 8,
    "grammar": '%llguidance start: "hi"',
})
s = save("36481-llguidance", status, body, dt)
s["expected"] = "HTTP 400: failed to parse grammar: llguidance is not enabled"
s["body"] = body[:400]
summary["probes"]["36481"] = s

# ---------- #36442 claim 1: enable_thinking type masking ----------
c1 = {}
controls = [
    ("bool_true", True),
    ("bool_false", False),
    ("string_yes", "yes"),
    ("number_1", 1),
    ("number_0", 0),
    ("null", None),
    ("array", []),
    ("object", {}),
]
for key, val in controls:
    body_req = {
        "messages": [{"role": "user", "content": "Hi"}],
        "temperature": 0, "max_tokens": 8, "verbose": True,
        "chat_template_kwargs": {"enable_thinking": val},
    }
    status, body, dt = post("/v1/chat/completions", body_req)
    rec = save("36442-claim1-" + key, status, body, dt)
    rec["value"] = val
    if status == 200:
        try:
            d = json.loads(body)
            rec["prompt_tail"] = d.get("__verbose", {}).get("prompt", "")[-140:]
            rec["message_has_reasoning"] = "reasoning_content" in d["choices"][0]["message"]
            rec["content"] = d["choices"][0]["message"].get("content")
        except Exception as exc:
            rec["parse_error"] = str(exc)
    c1[key] = rec
summary["probes"]["36442-claim1"] = c1

# ---------- #36442 claim 2: reasoning_effort none + chat_template_kwargs override ----------
c2 = {}
reqs = {
    "effort_none_only": {
        "messages": [{"role": "user", "content": "Hi"}],
        "temperature": 0, "max_tokens": 16, "verbose": True,
        "reasoning_effort": "none",
    },
    "effort_none_plus_kwarg_true": {
        "messages": [{"role": "user", "content": "Hi"}],
        "temperature": 0, "max_tokens": 16, "verbose": True,
        "reasoning_effort": "none",
        "chat_template_kwargs": {"enable_thinking": True},
    },
    "kwarg_false_control": {
        "messages": [{"role": "user", "content": "Hi"}],
        "temperature": 0, "max_tokens": 16, "verbose": True,
        "chat_template_kwargs": {"enable_thinking": False},
    },
}
for key, req in reqs.items():
    status, body, dt = post("/v1/chat/completions", req)
    rec = save("36442-claim2-" + key, status, body, dt)
    if status == 200:
        d = json.loads(body)
        rec["prompt_tail"] = d.get("__verbose", {}).get("prompt", "")[-160:]
        msg = d["choices"][0]["message"]
        rec["has_reasoning_content"] = "reasoning_content" in msg
        rec["finish_reason"] = d["choices"][0].get("finish_reason")
        rec["completion_tokens"] = d["usage"]["completion_tokens"]
    c2[key] = rec
summary["probes"]["36442-claim2"] = c2

# ---------- #36447: unmapped client keys override operator defaults ----------
passthrough_req = {
    "messages": [{"role": "user", "content": "List the integers 1 through 20 separated by spaces."}],
    "temperature": 0, "max_tokens": 4,
    "n_predict": 24, "verbose": True, "id_slot": 0,
    "cache_prompt": False, "unknown_key": "should_be_ignored",
}
status, body, dt = post("/v1/chat/completions", passthrough_req)
rec = save("36447-passthrough", status, body, dt)
if status == 200:
    d = json.loads(body)
    verbose = d.get("__verbose") or {}
    rec["has_verbose"] = bool(verbose)
    rec["verbose_keys"] = list(verbose.keys())
    rec["verbose_prompt_len"] = len(verbose.get("prompt", ""))
    rec["verbose_id_slot"] = verbose.get("id_slot")
    rec["completion_tokens"] = d["usage"]["completion_tokens"]
    rec["finish_reason"] = d["choices"][0].get("finish_reason")
    rec["content"] = d["choices"][0]["message"].get("content")
summary["probes"]["36447"] = rec

# ---------- #36597: EOG inside a thinking block -> empty content + finish_reason stop ----------
c36597 = {}
think_req = {
    "messages": [{"role": "user", "content": "What is 2+2? Think briefly, then answer."}],
    "temperature": 0, "max_tokens": 48, "verbose": True,
    "chat_template_kwargs": {"enable_thinking": True},
}
status, body, dt = post("/v1/chat/completions", think_req)
rec = save("36597-thinking-control", status, body, dt)
if status == 200:
    d = json.loads(body)
    msg = d["choices"][0]["message"]
    rec["prompt_tail"] = d.get("__verbose", {}).get("prompt", "")[-120:]
    rec["finish_reason"] = d["choices"][0].get("finish_reason")
    rec["content"] = msg.get("content")
    rec["reasoning_content"] = msg.get("reasoning_content")
    rec["completion_tokens"] = d["usage"]["completion_tokens"]
c36597["thinking_control"] = rec

eog_req = dict(think_req)
eog_req["logit_bias"] = {str(EOS_ID): 100}
status, body, dt = post("/v1/chat/completions", eog_req)
rec = save("36597-eog-in-thinking", status, body, dt)
if status == 200:
    d = json.loads(body)
    msg = d["choices"][0]["message"]
    rec["prompt_tail"] = d.get("__verbose", {}).get("prompt", "")[-120:]
    rec["finish_reason"] = d["choices"][0].get("finish_reason")
    rec["content"] = msg.get("content")
    rec["reasoning_content"] = msg.get("reasoning_content")
    rec["message_keys"] = sorted(msg.keys())
    rec["completion_tokens"] = d["usage"]["completion_tokens"]
    rec["empty_content_and_stop"] = (
        (msg.get("content") or "") == "" and d["choices"][0].get("finish_reason") == "stop"
    )
c36597["eog_in_thinking"] = rec

eog_budget_req = dict(eog_req)
eog_budget_req["reasoning_budget_tokens"] = 131072
status, body, dt = post("/v1/chat/completions", eog_budget_req)
rec = save("36597-eog-in-thinking-budget", status, body, dt)
if status == 200:
    d = json.loads(body)
    msg = d["choices"][0]["message"]
    rec["prompt_tail"] = d.get("__verbose", {}).get("prompt", "")[-120:]
    rec["finish_reason"] = d["choices"][0].get("finish_reason")
    rec["content"] = msg.get("content")
    rec["reasoning_content"] = msg.get("reasoning_content")
    rec["completion_tokens"] = d["usage"]["completion_tokens"]
    rec["empty_content_and_stop"] = (
        (msg.get("content") or "") == "" and d["choices"][0].get("finish_reason") == "stop"
    )
c36597["eog_in_thinking_with_budget_sampler"] = rec
summary["probes"]["36597"] = c36597

# ---------- #21255 (streaming tool call: no markup leak on a chunk/token boundary) ----------
tools = [{
    "type": "function",
    "function": {
        "name": "set_guard",
        "description": "Set a guard",
        "parameters": {
            "type": "object",
            "properties": {"enabled": {"type": "boolean"}, "expr": {"type": "string"}},
            "required": ["enabled", "expr"],
        },
    },
}]
stream_req = {
    "messages": [{"role": "user", "content": "Call set_guard with enabled true and expr 'hello world'."}],
    "temperature": 0, "max_tokens": 128, "stream": True,
    "chat_template_kwargs": {"enable_thinking": False},
    "tools": tools,
    "tool_choice": {"type": "function", "function": {"name": "set_guard"}},
}
status, body, dt = post("/v1/chat/completions", stream_req)
rec = save("21255-stream-tool-call.sse", status, body, dt)
content_parts = []
tool_call_fragments = []
finish_reasons = []
chunk_count = 0
for line in body.splitlines():
    if not line.startswith("data: "):
        continue
    payload = line[6:].strip()
    if payload == "[DONE]":
        continue
    chunk_count += 1
    try:
        ev = json.loads(payload)
    except Exception:
        continue
    for ch in ev.get("choices", []):
        if ch.get("finish_reason"):
            finish_reasons.append(ch["finish_reason"])
        delta = ch.get("delta", {})
        if isinstance(delta.get("content"), str):
            content_parts.append(delta["content"])
        for tc in (delta.get("tool_calls") or []):
            fn = tc.get("function") or {}
            tool_call_fragments.append({
                "index": tc.get("index"),
                "id": tc.get("id"),
                "name": fn.get("name"),
                "arguments": fn.get("arguments"),
            })
content_text = "".join(content_parts)
markup = [m for m in ("<tool_call", "</tool_call>", "<function=", "<parameter=", "</parameter>") if m in content_text]
assembled = {}
for frag in tool_call_fragments:
    idx = frag["index"] or 0
    a = assembled.setdefault(idx, {"name": None, "arguments": ""})
    if frag["name"]:
        a["name"] = frag["name"]
    if frag["arguments"]:
        a["arguments"] += frag["arguments"]
rec.update({
    "sse_chunks": chunk_count,
    "content_text": content_text,
    "markup_in_content": markup,
    "tool_call_delta_fragments": len(tool_call_fragments),
    "tool_call_deltas": tool_call_fragments,
    "assembled_tool_calls": assembled,
    "finish_reasons": finish_reasons,
})
summary["probes"]["21255_stream"] = rec

out = os.path.join(OUT, "main-summary.json")
with open(out, "w", encoding="utf-8") as f:
    json.dump(summary, f, indent=1)
print(json.dumps(summary, indent=1))
