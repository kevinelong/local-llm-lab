# Evidence: the-two-argument-tool-call-assertion-covers-the-parser-cases

Date: 2026-12-17.

## Change

`tools/tool_call_assertion.py` added (new file; gate `tools/gate-tool-call-assertion.py` unchanged, it
already required `--selftest` to exit 0 and name the seven cases). The tool declares a two-property
tool, `set_guard(enabled: boolean, expr: string)`, parses OpenAI/Ollama-style non-streaming JSON and
SSE replies, and asserts both declared arguments arrive with their declared types and expected values.
It checks HTML-escape residue (`\u003c`, `&lt;`, `&amp;`, etc.), stray closing tags (`</parameter>`,
`</tool_call>`, `</function>`, `<parameter=`), `tools + response_format` no-tool-call refusals, and
prose text preserved beside the call. `--selftest` runs the seven parser-facing cases offline; each
case has passing JSON and SSE fixtures plus malformed controls that must be refused for the named
reason. No model is loaded and no network is used by `--selftest`.

Cases and what their malformed controls cover:

- `two_property_tool_json` - dropped second property (`arguments: {}` and `{"enabled": true}` only).
- `two_property_tool_stream` - fragments split across deltas; stream dropping `expr`; truncated JSON.
- `boolean_round_trip` - `true`/`false` booleans in JSON and SSE; `"true"` string and Python `True`.
- `response_format_refusal` - content-only schema-valid invented answer and explicit refusal with no
  tool call when the request carried `response_format`.
- `html_escaping` - `x < 5 && y > 2 <b>ok</b>` arrives intact; literal `\u003c`/`&amp;`/`&lt;` fails.
- `stray_closing_parameter` - clean argument passes; a leaked `</parameter>` fails.
- `text_plus_call` - prose plus a tool call; text-only reply and dropped text both fail.

## Check run after the last edit

```
$ python tools/tool_call_assertion.py --selftest
ok    two_property_tool_json: JSON ok x1, SSE ok x1 (json [enabled:boolean=True, expr:string='path/to/file']; sse [enabled:boolean=True, expr:string='path/to/file']); malformed control refused (missing argument 'enabled'; missing argument 'expr')
ok    two_property_tool_stream: JSON ok x1, SSE ok x1 (json [enabled:boolean=False, expr:string='run the gate']; sse [enabled:boolean=False, expr:string='run the gate']); malformed control refused (malformed arguments JSON; missing argument 'expr')
ok    boolean_round_trip: JSON ok x2, SSE ok x2 (json [enabled:boolean=True, expr:string='toggle']; json [enabled:boolean=False, expr:string='toggle']; sse [enabled:boolean=True, expr:string='toggle']; sse [enabled:boolean=False, expr:string='toggle']); malformed control refused (argument 'enabled' declared boolean arrived as string; malformed arguments JSON)
ok    response_format_refusal: JSON ok x1, SSE ok x1 (json [enabled:boolean=True, expr:string='from schema']; sse [enabled:boolean=True, expr:string='from schema']); malformed control refused (response_format refusal)
ok    html_escaping: JSON ok x1, SSE ok x1 (json [enabled:boolean=True, expr:string='x < 5 && y > 2 <b>ok</b>']; sse [enabled:boolean=True, expr:string='x < 5 && y > 2 <b>ok</b>']); malformed control refused (html-escaped)
ok    stray_closing_parameter: JSON ok x1, SSE ok x1 (json [enabled:boolean=True, expr:string='keep this']; sse [enabled:boolean=True, expr:string='keep this']); malformed control refused (stray closing tag)
ok    text_plus_call: JSON ok x1, SSE ok x1 (json [enabled:boolean=False, expr:string='notify']; sse [enabled:boolean=False, expr:string='notify']); malformed control refused (no tool call in reply; text not preserved)
selftest: ok (7 cases, 16 good JSON/SSE fixtures asserted with both declared arguments and their types, 18 malformed controls refused)
selftest_exit=0

$ python tools/gate-tool-call-assertion.py
gate: OK - two-argument tool-call assertion selftest covered 7 cases
gate_exit=0
```

CLI capture path proof (temporary files outside the repo): a good JSON capture exits 0
(`ok    json: {"enabled": true, "expr": "x < 5 && y > 2"}`); a capture with `"enabled": "true"` exits 1
with `argument 'enabled' declared boolean arrived as string ('true')`.

```
$ python tools/check-docs.py --root .
check-docs: 283 markdown file(s) under ...
check-docs: 18 row(s), docs/PLAN.json absent (git-ignored): index check skipped
check-docs: ok
docs_exit=0
```
