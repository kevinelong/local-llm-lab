#!/usr/bin/env python3
"""tool_call_assertion.py - offline, fixture-driven assertion for a two-property tool call.

Why this file exists: DECLARATION-TEMPLATE.md section 6 (`tool_call_two_arguments`) says a tool-call
row must declare a tool with TWO properties and assert that BOTH arguments arrive with their declared
types, in non-streaming JSON and in SSE. The parser cases this assertion covers are the ones llama.cpp,
Ollama and Strata shipped fixes for:

  two_property_tool_json      both declared properties arrive in a JSON reply; a dropped second
                              property fails (llama.cpp #34529 returns arguments: {} with two props)
  two_property_tool_stream    the same over SSE, with argument fragments split across deltas
  boolean_round_trip          JSON booleans stay booleans: not "true" strings, not Python True
                              (Ollama #20513/#20477 class)
  response_format_refusal     tools + response_format must still return a tool call; a schema-valid
                              invented answer with no tool call is refused (Ollama #20531/#20533)
  html_escaping               <, > and & arrive intact, not as \\u003c or &lt; entities
                              (Ollama #20473/#20477/#20478)
  stray_closing_parameter     a stray </parameter> does not leak into an argument value
  text_plus_call              prose text plus a tool call in one reply: text preserved and both
                              arguments arrive

The self-test loads no model and touches no network. It builds parser-facing response fixtures, asserts
each passing fixture in both JSON and SSE, and requires one or more malformed controls per case to fail
for the named reason. Exit 0 when every case passes; 1 otherwise.

Usage:
  python tools/tool_call_assertion.py --selftest
  python tools/tool_call_assertion.py --json FILE --sse FILE --enabled true --expr "x < 5"
  python tools/tool_call_assertion.py --endpoint http://127.0.0.1:8080 --model MODEL --enabled false --expr text
"""
import argparse
import json
import sys
import urllib.request
from pathlib import Path

TOOL_NAME = "set_guard"
TOOL_DECL = {
    "type": "function",
    "function": {
        "name": TOOL_NAME,
        "description": "Set a guard's enabled state and its expression.",
        "parameters": {
            "type": "object",
            "properties": {
                "enabled": {"type": "boolean"},
                "expr": {"type": "string"},
            },
            "required": ["enabled", "expr"],
            "additionalProperties": False,
        },
    },
}
DECLARED = {"enabled": "boolean", "expr": "string"}


class ToolCallFailure(AssertionError):
    """One or more named failures in a tool-call response."""

    def __init__(self, reasons):
        if isinstance(reasons, str):
            reasons = [reasons]
        self.reasons = list(reasons)
        super().__init__("; ".join(self.reasons))


def _type_name(value):
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, str):
        return "string"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, dict):
        return "object"
    if isinstance(value, list):
        return "array"
    if value is None:
        return "null"
    return type(value).__name__


def _decode_arguments(raw):
    """Return (parsed_object, raw_text); raise ToolCallFailure on anything not a JSON object."""
    if isinstance(raw, dict):
        return raw, json.dumps(raw)
    if not isinstance(raw, str):
        raise ToolCallFailure("arguments is %s, expected JSON string or object" % _type_name(raw))
    if not raw.strip():
        raise ToolCallFailure("arguments is empty (second property dropped?)")
    try:
        parsed = json.loads(raw)
    except ValueError as exc:
        raise ToolCallFailure("malformed arguments JSON: %s" % exc)
    if not isinstance(parsed, dict):
        raise ToolCallFailure("arguments JSON is %s, expected object" % _type_name(parsed))
    return parsed, raw


def parse_json_response(payload):
    """Parse a non-streaming OpenAI/Ollama-style reply into calls, text, refusal."""
    if isinstance(payload, (bytes, bytearray)):
        payload = payload.decode("utf-8")
    if isinstance(payload, str):
        try:
            payload = json.loads(payload)
        except ValueError as exc:
            raise ToolCallFailure("response is not JSON: %s" % exc)
    if not isinstance(payload, dict):
        raise ToolCallFailure("response JSON is %s, expected object" % _type_name(payload))
    message = None
    finish_reason = None
    choices = payload.get("choices")
    if isinstance(choices, list) and choices:
        choice = choices[0] if isinstance(choices[0], dict) else {}
        message = choice.get("message")
        finish_reason = choice.get("finish_reason")
    if message is None and isinstance(payload.get("message"), dict):
        message = payload["message"]
    if not isinstance(message, dict):
        raise ToolCallFailure("response has no message object")
    content = message.get("content")
    if content is None:
        text = ""
    elif isinstance(content, str):
        text = content
    else:
        text = json.dumps(content)
    raw_calls = message.get("tool_calls")
    if raw_calls is not None and not isinstance(raw_calls, list):
        raise ToolCallFailure("message.tool_calls is %s, expected array" % _type_name(raw_calls))
    calls = []
    for i, tc in enumerate(raw_calls or []):
        if not isinstance(tc, dict):
            raise ToolCallFailure("tool_calls[%d] is %s, expected object" % (i, _type_name(tc)))
        fn = tc.get("function")
        if not isinstance(fn, dict):
            raise ToolCallFailure("tool_calls[%d] has no function object" % i)
        calls.append({"id": tc.get("id"), "name": fn.get("name"), "arguments": fn.get("arguments")})
    return {
        "calls": calls,
        "text": text,
        "refusal": message.get("refusal"),
        "finish_reason": finish_reason,
        "source": "json",
    }


def _sse_events(raw):
    if isinstance(raw, (bytes, bytearray)):
        raw = raw.decode("utf-8")
    if isinstance(raw, str):
        events = []
        for lineno, line in enumerate(raw.splitlines(), 1):
            line = line.strip()
            if not line or line.startswith(":"):
                continue
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            try:
                events.append(json.loads(data))
            except ValueError as exc:
                raise ToolCallFailure("malformed SSE JSON on line %d: %s" % (lineno, exc))
        if not events:
            raise ToolCallFailure("SSE capture has no data events")
        return events
    if isinstance(raw, list):
        return raw
    raise ToolCallFailure("SSE capture is %s, expected text or event list" % _type_name(raw))


def parse_sse_stream(raw):
    """Reassemble SSE deltas into calls, text, refusal."""
    events = _sse_events(raw)
    slots = {}
    text_parts = []
    finish_reason = None
    refusal = None
    for n, ev in enumerate(events):
        if not isinstance(ev, dict):
            raise ToolCallFailure("SSE event %d is %s, expected object" % (n, _type_name(ev)))
        if ev.get("error"):
            raise ToolCallFailure("SSE stream error: %r" % (ev.get("error"),))
        choices = ev.get("choices")
        if isinstance(choices, list) and choices:
            choice = choices[0] if isinstance(choices[0], dict) else {}
            delta = choice.get("delta")
            if not isinstance(delta, dict):
                delta = choice.get("message") if isinstance(choice.get("message"), dict) else {}
            if choice.get("finish_reason"):
                finish_reason = choice["finish_reason"]
        elif isinstance(ev.get("message"), dict):
            delta = ev["message"]
            if ev.get("done_reason"):
                finish_reason = ev["done_reason"]
        else:
            continue
        if delta.get("refusal"):
            refusal = delta["refusal"]
        content = delta.get("content")
        if isinstance(content, str):
            text_parts.append(content)
        for pos, tc in enumerate(delta.get("tool_calls") or []):
            if not isinstance(tc, dict):
                raise ToolCallFailure("SSE tool_calls[%d] is %s, expected object" % (pos, _type_name(tc)))
            idx = tc.get("index", pos)
            slot = slots.setdefault(idx, {"id": None, "name": "", "arguments": ""})
            if tc.get("id"):
                slot["id"] = tc["id"]
            fn = tc.get("function")
            if isinstance(fn, dict):
                name = fn.get("name")
                if isinstance(name, str) and name:
                    if not slot["name"]:
                        slot["name"] = name
                    elif slot["name"] != name:
                        slot["name"] += name
                arg = fn.get("arguments")
                if isinstance(arg, dict):
                    arg = json.dumps(arg)
                if isinstance(arg, str) and arg:
                    slot["arguments"] += arg
    calls = [
        {"id": slots[i]["id"], "name": slots[i]["name"], "arguments": slots[i]["arguments"]}
        for i in sorted(slots)
    ]
    return {
        "calls": calls,
        "text": "".join(text_parts),
        "refusal": refusal,
        "finish_reason": finish_reason,
        "source": "sse",
    }


HTML_ESCAPES = ("\\u003c", "\\u003e", "\\u0026", "&lt;", "&gt;", "&amp;", "&#")
STRAY_TAGS = ("</parameter>", "</tool_call>", "</function>", "<parameter=")


def assert_tool_call(parsed, expected_args, *, expect_text=None,
                     request_had_response_format=False, declared=None, tool_name=TOOL_NAME):
    """Assert both declared arguments arrive, with their declared types and values."""
    declared = declared or DECLARED
    reasons = []
    calls = parsed.get("calls") or []
    args = None
    if not calls:
        if request_had_response_format:
            detail = " (refusal=%r)" % (parsed.get("refusal"),) if parsed.get("refusal") else ""
            reasons.append(
                "response_format refusal: no tool call in reply - response_format constrained the whole reply%s"
                % detail
            )
        else:
            reasons.append("no tool call in reply")
    elif len(calls) != 1:
        reasons.append("expected 1 tool call, got %d" % len(calls))
    else:
        call = calls[0]
        if call.get("name") != tool_name:
            reasons.append("tool name %r != declared %r" % (call.get("name"), tool_name))
        try:
            args, _raw = _decode_arguments(call.get("arguments"))
        except ToolCallFailure as exc:
            reasons.extend(exc.reasons)
        if args is not None:
            for prop, typ in declared.items():
                if prop not in args:
                    reasons.append("missing argument %r" % prop)
                    continue
                value = args[prop]
                got_type = _type_name(value)
                if got_type != typ:
                    reasons.append(
                        "argument %r declared %s arrived as %s (%r)" % (prop, typ, got_type, value)
                    )
                    continue
                if isinstance(value, str):
                    for token in HTML_ESCAPES:
                        if token in value:
                            reasons.append("argument %r carries html-escaped text %r" % (prop, token))
                            break
                    for token in STRAY_TAGS:
                        if token in value:
                            reasons.append("argument %r carries stray closing tag %r" % (prop, token))
                            break
                if prop in expected_args:
                    wanted = expected_args[prop]
                    if type(value) is not type(wanted) or value != wanted:
                        reasons.append("argument %r value %r != expected %r" % (prop, value, wanted))
            for extra in args:
                if extra not in declared:
                    reasons.append("unexpected argument %r" % extra)
    if expect_text is not None:
        got_text = parsed.get("text") or ""
        if got_text != expect_text:
            if got_text == "":
                reasons.append("text not preserved: reply has no text (expected %r)" % expect_text)
            else:
                reasons.append("text mismatch: got %r expected %r" % (got_text, expect_text))
    if reasons:
        raise ToolCallFailure(reasons)
    return {
        "name": calls[0]["name"],
        "arguments": args,
        "text": parsed.get("text", ""),
        "source": parsed.get("source"),
    }


def assert_json_reply(payload, expected_args, **kwargs):
    return assert_tool_call(parse_json_response(payload), expected_args, **kwargs)


def assert_sse_reply(raw, expected_args, **kwargs):
    return assert_tool_call(parse_sse_stream(raw), expected_args, **kwargs)


# --- fixture builders (offline parser-facing shapes) ---------------------------------------------

def make_json_response(*, arguments=None, raw_arguments=None, text=None, tool_name=TOOL_NAME,
                       refusal=None, include_call=None):
    has_call = include_call if include_call is not None else (arguments is not None or raw_arguments is not None)
    message = {"role": "assistant", "content": text}
    if refusal is not None:
        message["refusal"] = refusal
    if has_call:
        args_text = raw_arguments if raw_arguments is not None else json.dumps(arguments)
        message["tool_calls"] = [{
            "id": "call_1",
            "type": "function",
            "function": {"name": tool_name, "arguments": args_text},
        }]
        finish = "tool_calls"
    else:
        if message["content"] is None:
            message["content"] = ""
        finish = "stop"
    return {
        "id": "chatcmpl-selftest",
        "object": "chat.completion",
        "choices": [{"index": 0, "message": message, "finish_reason": finish}],
    }


def make_sse_response(*, arguments=None, raw_arguments=None, text=None, chunks=None,
                      tool_name=TOOL_NAME, include_call=True):
    args_text = raw_arguments if raw_arguments is not None else json.dumps(arguments)
    if chunks is None:
        chunks = [args_text[i:i + 11] for i in range(0, len(args_text), 11)]
    lines = []

    def emit(delta, finish=None):
        event = {
            "id": "chatcmpl-selftest",
            "object": "chat.completion.chunk",
            "choices": [{"index": 0, "delta": delta, "finish_reason": finish}],
        }
        lines.append("data: " + json.dumps(event))
        lines.append("")

    if text:
        mid = max(1, len(text) // 2)
        emit({"role": "assistant", "content": text[:mid]})
        emit({"content": text[mid:]})
    else:
        emit({"role": "assistant", "content": ""})
    if include_call:
        first = True
        for chunk in chunks:
            if not chunk:
                continue
            if first:
                emit({"tool_calls": [{
                    "index": 0,
                    "id": "call_1",
                    "type": "function",
                    "function": {"name": tool_name, "arguments": chunk},
                }]})
                first = False
            else:
                emit({"tool_calls": [{"index": 0, "function": {"arguments": chunk}}]})
        emit({}, finish="tool_calls")
    else:
        emit({}, finish="stop")
    lines.append("data: [DONE]")
    lines.append("")
    return "\n".join(lines) + "\n"


def _good(source, payload, expected, **kwargs):
    return {"source": source, "payload": payload, "expected": expected, "kwargs": kwargs}


def _bad(source, payload, expected, reason, **kwargs):
    return {"source": source, "payload": payload, "expected": expected, "kwargs": kwargs, "reason": reason}


# --- the seven self-test cases ---------------------------------------------------------------------

def case_two_property_tool_json():
    expected = {"enabled": True, "expr": "path/to/file"}
    return {
        "expected": expected,
        "good": [
            _good("json", make_json_response(arguments=expected), expected),
            _good("sse", make_sse_response(arguments=expected), expected),
        ],
        "malformed": [
            _bad("json", make_json_response(raw_arguments="{}"), expected, "missing argument 'enabled'"),
            _bad("json", make_json_response(arguments={"enabled": True}), expected, "missing argument 'expr'"),
        ],
    }


def case_two_property_tool_stream():
    expected = {"enabled": False, "expr": "run the gate"}
    chunks = ['{"enabled": fal', 'se, "expr": "run ', 'the gate"}']
    return {
        "expected": expected,
        "good": [
            _good("json", make_json_response(arguments=expected), expected),
            _good("sse", make_sse_response(arguments=expected, chunks=chunks), expected),
        ],
        "malformed": [
            _bad("sse", make_sse_response(raw_arguments='{"enabled": false}',
                                          chunks=['{"enabled": fal', 'se}']),
                 expected, "missing argument 'expr'"),
            _bad("sse", make_sse_response(raw_arguments='{"enabled": false, "expr": "run',
                                          chunks=['{"enabled": false, ', '"expr": "run']),
                 expected, "malformed arguments JSON"),
        ],
    }


def case_boolean_round_trip():
    expected_true = {"enabled": True, "expr": "toggle"}
    expected_false = {"enabled": False, "expr": "toggle"}
    return {
        "expected": expected_true,
        "good": [
            _good("json", make_json_response(arguments=expected_true), expected_true),
            _good("json", make_json_response(arguments=expected_false), expected_false),
            _good("sse", make_sse_response(arguments=expected_true), expected_true),
            _good("sse", make_sse_response(arguments=expected_false), expected_false),
        ],
        "malformed": [
            _bad("json", make_json_response(raw_arguments='{"enabled": "true", "expr": "toggle"}'),
                 expected_true, "argument 'enabled' declared boolean arrived as string"),
            _bad("sse", make_sse_response(raw_arguments='{"enabled": "true", "expr": "toggle"}'),
                 expected_true, "argument 'enabled' declared boolean arrived as string"),
            _bad("json", make_json_response(raw_arguments='{"enabled": True, "expr": "toggle"}'),
                 expected_true, "malformed arguments JSON"),
        ],
    }


def case_response_format_refusal():
    expected = {"enabled": True, "expr": "from schema"}
    kwargs = {"request_had_response_format": True}
    invented = '{"enabled": true, "expr": "invented"}'
    return {
        "expected": expected,
        "good": [
            _good("json", make_json_response(arguments=expected), expected, **kwargs),
            _good("sse", make_sse_response(arguments=expected), expected, **kwargs),
        ],
        "malformed": [
            _bad("json", make_json_response(text=invented, include_call=False),
                 expected, "response_format refusal", **kwargs),
            _bad("sse", make_sse_response(text=invented, include_call=False),
                 expected, "response_format refusal", **kwargs),
            _bad("json", make_json_response(text=None, refusal="I cannot comply", include_call=False),
                 expected, "response_format refusal", **kwargs),
        ],
    }


def case_html_escaping():
    expected = {"enabled": True, "expr": "x < 5 && y > 2 <b>ok</b>"}
    mangled = "x \\u003c 5 &amp;&amp; y \\u003e 2 \\u003cb\\u003eok\\u003c/b\\u003e"
    chunks = ['{"enabled": true, ', '"expr": "x < 5 && ', 'y > 2 <b>ok</b>"}']
    return {
        "expected": expected,
        "good": [
            _good("json", make_json_response(arguments=expected), expected),
            _good("sse", make_sse_response(arguments=expected, chunks=chunks), expected),
        ],
        "malformed": [
            _bad("json", make_json_response(arguments={"enabled": True, "expr": mangled}),
                 expected, "html-escaped"),
            _bad("sse", make_sse_response(arguments={"enabled": True, "expr": "x &lt; 5 && y &gt; 2"}),
                 expected, "html-escaped"),
        ],
    }


def case_stray_closing_parameter():
    expected = {"enabled": True, "expr": "keep this"}
    return {
        "expected": expected,
        "good": [
            _good("json", make_json_response(arguments=expected), expected),
            _good("sse", make_sse_response(arguments=expected), expected),
        ],
        "malformed": [
            _bad("json", make_json_response(arguments={"enabled": True, "expr": "keep this</parameter>"}),
                 expected, "stray closing tag"),
            _bad("sse", make_sse_response(arguments={"enabled": True, "expr": "</parameter>keep this"}),
                 expected, "stray closing tag"),
        ],
    }


def case_text_plus_call():
    expected = {"enabled": False, "expr": "notify"}
    text = "I checked the file; applying the guard now."
    kwargs = {"expect_text": text}
    return {
        "expected": expected,
        "good": [
            _good("json", make_json_response(arguments=expected, text=text), expected, **kwargs),
            _good("sse", make_sse_response(arguments=expected, text=text), expected, **kwargs),
        ],
        "malformed": [
            _bad("json", make_json_response(text=text, include_call=False),
                 expected, "no tool call in reply", **kwargs),
            _bad("sse", make_sse_response(text=text, include_call=False),
                 expected, "no tool call in reply", **kwargs),
            _bad("json", make_json_response(arguments=expected, text=None),
                 expected, "text not preserved", **kwargs),
            _bad("sse", make_sse_response(arguments=expected, text=None),
                 expected, "text not preserved", **kwargs),
        ],
    }


CASES = [
    ("two_property_tool_json", case_two_property_tool_json),
    ("two_property_tool_stream", case_two_property_tool_stream),
    ("boolean_round_trip", case_boolean_round_trip),
    ("response_format_refusal", case_response_format_refusal),
    ("html_escaping", case_html_escaping),
    ("stray_closing_parameter", case_stray_closing_parameter),
    ("text_plus_call", case_text_plus_call),
]


def _assert_good(item):
    if item["source"] == "json":
        return assert_json_reply(item["payload"], item["expected"], **item["kwargs"])
    return assert_sse_reply(item["payload"], item["expected"], **item["kwargs"])


def run_selftest():
    failures = []
    lines = []
    total_good = 0
    total_bad = 0
    for name, builder in CASES:
        spec = builder()
        case_failures = []
        json_ok = 0
        sse_ok = 0
        typed = []
        for item in spec["good"]:
            try:
                result = _assert_good(item)
            except ToolCallFailure as exc:
                case_failures.append("good %s fixture failed: %s" % (item["source"], exc))
                continue
            for prop in DECLARED:
                if prop not in result["arguments"]:
                    case_failures.append("good %s fixture did not return %r" % (item["source"], prop))
            note = ", ".join(
                "%s:%s=%r" % (k, _type_name(result["arguments"][k]), result["arguments"][k])
                for k in sorted(result["arguments"])
            )
            typed.append("%s [%s]" % (item["source"], note))
            if item["source"] == "json":
                json_ok += 1
            else:
                sse_ok += 1
            total_good += 1
        if json_ok == 0:
            case_failures.append("no passing JSON fixture")
        if sse_ok == 0:
            case_failures.append("no passing SSE fixture")
        refused = []
        for item in spec["malformed"]:
            total_bad += 1
            try:
                _assert_good(item)
            except ToolCallFailure as exc:
                msg = str(exc)
                if item["reason"] not in msg:
                    case_failures.append(
                        "malformed %s control refused for wrong reason: %s (wanted %r)"
                        % (item["source"], msg, item["reason"])
                    )
                else:
                    refused.append(item["reason"])
            else:
                case_failures.append(
                    "malformed %s control PASSED instead of failing (wanted %r)"
                    % (item["source"], item["reason"])
                )
        if not refused:
            case_failures.append("no malformed control was refused")
        if case_failures:
            failures.extend("%s: %s" % (name, f) for f in case_failures)
            lines.append("FAIL  %s" % name)
        else:
            lines.append(
                "ok    %s: JSON ok x%d, SSE ok x%d (%s); malformed control refused (%s)"
                % (name, json_ok, sse_ok, "; ".join(typed), "; ".join(sorted(set(refused))))
            )
    for line in lines:
        print(line)
    if failures:
        print("selftest: FAIL (%d problem(s))" % len(failures), file=sys.stderr)
        for f in failures:
            print("  " + f, file=sys.stderr)
        return 1
    print(
        "selftest: ok (%d cases, %d good JSON/SSE fixtures asserted with both declared arguments "
        "and their types, %d malformed controls refused)"
        % (len(CASES), total_good, total_bad)
    )
    return 0


def _post_json(url, body):
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as resp:
        return resp.read().decode("utf-8")


def run_capture(args):
    if args.expr is None:
        print("tool_call_assertion: --expr is required with --json/--sse/--endpoint", file=sys.stderr)
        return 2
    expected = {"enabled": args.enabled == "true", "expr": args.expr}
    kwargs = {"expect_text": args.expect_text, "request_had_response_format": args.response_format}
    failed = False
    for source, path in (("json", args.json_file), ("sse", args.sse_file)):
        if not path:
            continue
        try:
            payload = Path(path).read_text(encoding="utf-8")
            if source == "json":
                result = assert_json_reply(payload, expected, **kwargs)
            else:
                result = assert_sse_reply(payload, expected, **kwargs)
            print("ok    %s: %s" % (source, json.dumps(result["arguments"], sort_keys=True)))
        except ToolCallFailure as exc:
            print("FAIL  %s: %s" % (source, exc), file=sys.stderr)
            failed = True
    if args.endpoint:
        url = args.endpoint.rstrip("/")
        if not url.endswith("/v1/chat/completions"):
            url = url + "/v1/chat/completions"
        prompt = "Call %s with enabled=%s and expr=%s." % (
            TOOL_NAME, "true" if expected["enabled"] else "false", json.dumps(expected["expr"])
        )
        base = {
            "model": args.model or "model",
            "messages": [{"role": "user", "content": prompt}],
            "tools": [TOOL_DECL],
            "temperature": 0,
        }
        for source, stream in (("json", False), ("sse", True)):
            try:
                raw = _post_json(url, dict(base, stream=stream))
                if source == "json":
                    result = assert_json_reply(raw, expected, **kwargs)
                else:
                    result = assert_sse_reply(raw, expected, **kwargs)
                print("ok    %s: %s" % (source, json.dumps(result["arguments"], sort_keys=True)))
            except ToolCallFailure as exc:
                print("FAIL  %s: %s" % (source, exc), file=sys.stderr)
                failed = True
    return 1 if failed else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Assert a two-property tool call in JSON and SSE.")
    parser.add_argument("--selftest", action="store_true",
                        help="run the offline fixture self-test and exit")
    parser.add_argument("--json", dest="json_file", help="captured non-streaming response file")
    parser.add_argument("--sse", dest="sse_file", help="captured SSE response file")
    parser.add_argument("--enabled", choices=("true", "false"), default="true",
                        help="expected boolean value of the declared 'enabled' argument")
    parser.add_argument("--expr", help="expected string value of the declared 'expr' argument")
    parser.add_argument("--expect-text", help="expected prose text beside the tool call")
    parser.add_argument("--response-format", action="store_true",
                        help="the request carried tools and response_format, so a no-call reply is a refusal")
    parser.add_argument("--endpoint", help="live endpoint base URL (e.g. http://127.0.0.1:8080)")
    parser.add_argument("--model", help="model id for --endpoint")
    args = parser.parse_args(argv)
    if args.selftest:
        return run_selftest()
    if args.json_file or args.sse_file or args.endpoint:
        return run_capture(args)
    parser.print_help()
    return 2


if __name__ == "__main__":
    sys.exit(main())
