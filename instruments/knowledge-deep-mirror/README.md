# Knowledge instruments (mirror)

`knowledge_deep.py` and `knowledge_run.py` are mirrored here from `C:/Users/kevin/ai_bench/new-items-20261007/`, a
scratch area that is **not a git repository** - so the changes made there on 2026-12-04 would otherwise never be published.
This copy is the published record of the code that produced the results in `KNOWLEDGE-DEEP-2026-10-10.md` and
`BONSAI-2026-12-04.md`.

`../knowledge_deep.py` at the repository root is a launcher onto this file, not a copy, so the marking rule below
exists once. From the root:

```
python knowledge_deep.py --cap-selftest     # 8 checks, no engine, no corpus, no network
```

| change | why |
|---|---|
| `max_tokens_deep` (2048) for the facts and paper forms, and a reply cut at the cap marked `truncated` instead of scored | the two long forms were tagged `mmlu`, and `EngineResponder` gave every `mmlu` item the multiple-choice allowance - **512 tokens** - so the `max_tokens_math=1600` the driver passed applied to nothing. Measured 2026-12-05 on the Qwen4 row: a ~550-word paper stopped mid-sentence at **395 words** ("...would place the") and the fact list lost its **25th** item, while the Coder run happened to finish a sentence at 414. `finish_reason=length` now marks that reply, `summarize_lengths` leaves it out of every mean, and the form reports `excluded_truncated`/`counted` - a cut reply looks exactly like a reply that chose to stop, so the flag is the only witness |
| `--reasoning-effort {none,low,medium,high,xhigh}` (was the constant `'none'`) | Ternary Bonsai's chat template accepts only `xhigh|medium|low` and returns **HTTP 500** (Jinja exception) on `none` |
| `--no-thinking` -> `chat_template_kwargs.enable_thinking = false` | Bonsai's thinking block leaks into `content`; three "ungrounded facts" in the first run were the prompt's own instructions echoed back. `enable_thinking: false` gives content-only output (`reasoning_content: null`); the `/no_think` prompt prefix does **not** |
| `topic_on_subject` compared lower-cased | it tested `'Mars'`/`'martian'` case-sensitively and scored a paper titled "...of **M**artian Regolith..." as off-subject 0/3 |
