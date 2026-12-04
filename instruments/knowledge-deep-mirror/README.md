# Knowledge instruments (mirror)

`knowledge_deep.py` and `knowledge_run.py` are mirrored here from `C:/Users/kevin/ai_bench/new-items-20261007/`, a
scratch area that is **not a git repository** - so the changes made there on 2026-12-04 would otherwise never be published.
This copy is the published record of the code that produced the results in `KNOWLEDGE-DEEP-2026-10-10.md` and
`BONSAI-2026-12-04.md`.

| change | why |
|---|---|
| `--reasoning-effort {none,low,medium,high,xhigh}` (was the constant `'none'`) | Ternary Bonsai's chat template accepts only `xhigh|medium|low` and returns **HTTP 500** (Jinja exception) on `none` |
| `--no-thinking` -> `chat_template_kwargs.enable_thinking = false` | Bonsai's thinking block leaks into `content`; three "ungrounded facts" in the first run were the prompt's own instructions echoed back. `enable_thinking: false` gives content-only output (`reasoning_content: null`); the `/no_think` prompt prefix does **not** |
| `topic_on_subject` compared lower-cased | it tested `'Mars'`/`'martian'` case-sensitively and scored a paper titled "...of **M**artian Regolith..." as off-subject 0/3 |
