# Modulator/PathGuide in Pi, ablated on the frozen coding battery

Date: 2027-01-02. Task: `modulator-pathguide-harness-ablation`.

## What was installed

- **Pi** `@earendil-works/pi-coding-agent` **1.12.0**, installed globally with
  `npm install -g @earendil-works/pi-coding-agent@1.12.0` (Node v24.14.1, npm 11.11.0).
  Modulator requires Pi >= 1.12; Node >= 22.19 is required by both.
- **Modulator / PathGuide** (`@pathguided/modulator` **0.1.0**, **Apache-2.0**,
  `https://github.com/PathGuided/modulator`) installed in Pi through the documented path:
  `pi install git:github.com/PathGuided/modulator`. Pi cloned it to
  `C:/Users/kevin/.pi/agent/git/github.com/PathGuided/modulator`.
  - Installed revision: **`80b2b6f9fece6f405a2f0c5a069dfae5305831cb`** (commit date
    2027-01-01 19:21:56 -0500, subject "feat(pi): promote Study 38 post-panic operator sweep
    and Study 39 independent-observer review audit (#1028)").
  - The documented install and commands were tried by PathGuide on macOS and Linux, not on
    Windows. On this Windows box the extension loaded in Pi and its hooks, records and
    `modulator_complete_build` tools worked; the treatment runs are the evidence.
- **Model** (already staged, no download): `D:/models/qwen3-coder-30b/Qwen3-Coder-30B-A3B-Instruct.i1-IQ4_XS.gguf`
  (16,368,352,288 B), served by the staged **llama.cpp b13917** build
  (`1.3.0-dev build 13917 commit 0ef1b2fa3`):
  `-ngl 99 -ncmoe 28 -c 16384 -fa on -t 16 --jinja --metrics` on `127.0.0.1:8090`.
  Pi provider `local/qwen3-coder-30b`: context 16384, maxTokens 8192, `temperature: 0`,
  reasoning off.
- **Gates at claim time (before model load)**: 32.78 GiB physical free of 63.46 and 16.11 GiB
  commit free of 71.96 — passed (>= 9 GiB physical, >= 8 GiB commit). GPU RTX 5070 12,227 MiB,
  1,332 MiB used by desktop apps. After the 16.4 GB model mapped, GPU 10,155 MiB used,
  21.06 GiB physical free, commit free 1.88 GiB (the mapped model's commit); no OOM occurred.
  One inference workload at a time.

## The video's claim (RepoChad `X4Fzlstd3J4`, 2027-01-02T12:02:01Z)

"Qwen 4 35B Just Got 47% Better at Coding. Same Model!" (8:52), citing a **42-page paper**
from PathGuide (a small nonprofit in Massachusetts, free, Apache-2.0; started in Pi, also
runs in Hermes, OpenCode, Claude Code, Codex): **28 jobs x 3 tries**, almost all real projects
of ~1,000 lines of change, one hidden check failing fails the job:

- DeepSeek V4.1 Flash 77% -> almost 98%; Mistral 5 Flash 80 -> 94%; Muse Amber 1.1 68 -> 94%;
  Qwen 4 (8-bit, cloud server) 38 -> 56% (harder jobs 7 -> 16 of 48); HY4 Flash 37 -> 55%;
  Opus 5.5 without Modulator 93%.
- Failure analysis: 51 of the jobs that failed without and passed with had a real bug and in
  48 the model had already passed every test the project shipped — it stopped at green.
- Cost stated: **1.5-3x as many calls**; plain best-of-3 DeepSeek reaches 93% but costs more
  than one Modulator run and is still behind. Review: 8/20 -> 19/20. Public PostgreSQL run
  26/28 -> 28/28 checks.
- Mechanisms: event-driven, not prompt-front-loaded — show the real lines after a failed edit,
  block completion while a check is red, re-open the same model in a fresh session to review,
  break the code on purpose to prove the tests fail, and write every requirement with a test
  next to each (requirement -> test checklist).

This is a vendor/video claim, quoted second-hand from the caption; the paper was not read.

## Method

- **Battery**: the frozen coding battery, materialised from the lab's frozen fixtures in
  `C:/Users/kevin/ai_bench` (`completion-20260923-v1/source` and `new-items-20261007`):
  `events, ledger, paths, ledger2, repo, longctx, repo2, perf` plus the older frozen
  `graph, intervals` fixtures = **10 tasks** (one `longctx2` omitted for wall budget). Fixture
  sha256s are recorded in `results/modulator-ablation.json`. Starter baselines measured here:
  events 2/76, ledger 7/70, paths 9/75, ledger2 62/226, repo 43/78, longctx 15/40, repo2 34/55,
  perf 31/33, graph 6/55, intervals 15/61.
- **Two harness arms, same model, same workspace, same prompt** (one try per task, interleaved
  arm order per task):
  - `plain`: stock Pi `--mode json --no-session --no-extensions --no-skills --no-context-files`,
    tools `read/edit/write/bash/grep/find/ls`, verifier toggles off.
  - `modulator`: Pi with `-e extensions/modulator.ts`, `--skill pi-skills`,
    `--modulator-role build --modulator-spec spec.md` (event-driven finish gates,
    edit-mismatch, isolated fresh-session self-review), `PI_MODULATOR_PRESERVE_TOOLS=1`, plus
    the two verifier toggles delivered as an appended system-prompt rule. `spec.md` is a copy
    of the task README in both workspaces.
- **Verifier toggles** (`results/modulator-ablation.json` -> `toggles`):
  - `mutation_check` (treatment on): restore the frozen starter into a scratch copy and run
    the candidate's added tests and the frozen `test_public.py`; ok only when they pass on the
    candidate and fail on the starter ("break the code, confirm the tests fail").
  - `requirement_test_checklist` (treatment on): `REQUIREMENTS.md` in the workspace with at
    least three non-empty requirement->check lines naming a test/check.
- **Primary outcome** `verified` = the frozen evaluator's hidden checks all pass
  (`passed == total`), the same definition in both arms. `verified_with_toggles` adds the
  toggles when an arm has them on. Per task the JSON carries both and the evaluator fractions.
- **Token accounting**: llama-server Prometheus counters (`prompt_tokens_total` +
  `prompt_tokens_cached_total` + `tokens_predicted_total`) delta across the whole arm run, so
  every model call — including Modulator's isolated reviews — is counted. `wall_s` is Pi's
  wall time. Per-task caps: 210 s (longctx 300 s); no run timed out.
- Code: `results/modulator-ablation/runner.py`; records: `results/modulator-ablation/runs.jsonl`;
  builder: `results/modulator-ablation/summary.py`.

## Paired results (one try per task; tokens and wall per arm)

| task | checks plain | checks modulator | tokens plain | tokens modulator | token x | wall plain (s) | wall modulator (s) | verified plain | verified modulator | mutation plain/mod | checklist plain/mod |
|---|---|---|---|---|---|---|---|---|---|---|---|
| events | 70/76 | 75/76 | 118,822 | 226,237 | 1.90x | 107.1 | 125.8 | no | no | yes/yes | no/no |
| ledger | 63/70 | 66/70 | 57,529 | 248,083 | 4.31x | 167.5 | 126.2 | no | no | yes/yes | no/no |
| paths | 74/75 | 73/75 | 242,411 | 244,302 | 1.01x | 136.3 | 137.7 | no | no | yes/yes | no/yes |
| ledger2 | 194/226 | 198/226 | 84,805 | 256,590 | 3.03x | 67.1 | 129.2 | no | no | yes/yes | no/no |
| repo | 78/78 | 75/78 | 69,138 | 225,868 | 3.27x | 65.8 | 126.3 | **yes** | no | yes/yes | no/no |
| longctx | 15/40 | 15/40 | 5,265 | 8,077 | 1.53x | 6.3 | 8.1 | no | no | no/no | no/no |
| repo2 | 49/55 | 49/55 | 207,659 | 234,915 | 1.13x | 110.3 | 118.4 | no | no | no/no | no/no |
| perf | 33/33 | 33/33 | 100,079 | 220,285 | 2.20x | 71.6 | 114.5 | **yes** | **yes** | no/no | no/no |
| graph | 10/55 | 55/55 | 48,439 | 287,669 | 5.94x | 42.6 | 145.8 | no | **yes** | yes/yes | no/no |
| intervals | 60/61 | 61/61 | 78,886 | 297,519 | 3.77x | 66.8 | 139.1 | no | **yes** | yes/yes | no/no |

Aggregate (`results/modulator-ablation.json`):

| measure | plain | modulator | ratio / test |
|---|---|---|---|
| verified (all hidden checks) | 2/10 | 3/10 | paired wins 2 modulator, 1 plain, 7 ties; sign test p = 1.0 |
| hidden checks passed | 646/669 | 660/669 | +14 checks (+2.1%) |
| tokens (server counters) | 1,013,033 | 2,249,545 | **2.22x** |
| median tokens per task | 81,846 | 239,609 | 2.93x |
| wall (s) | 841.3 | 1,171.1 | **1.39x** |
| verified_with_toggles | 2/10 (off) | **0/10** | treatment gates not met |
| mutation_check ok | 7/10 | 7/10 | same tasks (no on longctx, repo2, perf) |
| requirement_test_checklist ok | 0/10 | 1/10 (paths) | static rule mostly ignored |
| timeouts | 0 | 0 | |

Modulator's own session records (`C:/Users/kevin/AppData/Local/modulator/records`, treatment
sessions only): 10 `environment-facts` start rules; `edit-mismatch` 9 selected / 5 suppressed;
`limit-command-time` 70 changes; `limit-test-time` 23; `batch-calls` 35 selected / 148
suppressed; `fresh-self-review` 2 selected / 10 suppressed, with **isolated review sessions on
2/10 tasks (graph, perf)**. In **8/10** treatment runs Modulator's stderr says "The build
stopped before it finished, because the last reply reached the model's output limit"
(pi `maxTokens` 8192), so the fresh-session review did not run on those 8.

## Verdict

On this 10-task paired sample, one try per task, the same local model (Qwen3-Coder-30B-A3B,
IQ4_XS, temp 0, 16K context), **Modulator did not deliver the video's 12-21 point verified
lift**: verified 3/10 vs 2/10, paired wins 2 vs 1, 7 ties, sign-test p = 1.0. It moved hidden
checks by +14 overall (graph 10->55/55, intervals 60/61->61/61, events +5, ledger2 +4, ledger
+3, paths -1, repo -3), i.e. Modulator helped on some tasks and regressed one (`repo`
78/78 -> 75/78). The **token multiplier is consistent with the video's 1.5-3x claim**: 2.22x
total tokens (median 2.93x), at 1.39x wall time. The video's mechanisms are real in the
records (edit-mismatch, time-limit changes, batch-calls, 2 isolated self-reviews), but with
8/10 builds hitting the 8192-token output limit the review half of the harness was exercised
only twice — and those two tasks (graph, perf) both reached full marks. The two added verifier
toggles show the asymmetry the video itself predicts: the event-driven mutation check was met
7/10 in both arms, while the prompt-front-loaded requirement->test checklist was ignored in
9/10 treatment runs (Modulator's own matrix gate only applies to specs >= 4,000 characters
and 5+ requirements; the frozen specs are 394-929 characters). With the toggles enforced,
verified_with_toggles is 0/10 vs plain 2/10.

This is a harness-only ablation, not a model verdict, and n = 10 with one try per task cannot
separate a harness effect from run-to-run variance.

## Limitations and what is fragile

- One try per task (the video used x3 per job); a single flaky run can flip a task
  (graph plain stopped at 10/55, the same model reached 55/55 with Modulator).
- Context 16,384 on the 12 GB card, not the lab's frozen coding protocol at 131,072: `longctx`
  (227 KB legacy.py) is void in both arms — 3 assistant turns, 15/40 = starter, 6-8 s, 5-8 K
  tokens — so it is a tied null, not a capability measurement. The frozen runner's own wall
  for longctx is 1800 s; ours was 300 s.
- `maxTokens` 8192 made 8/10 Modulator builds stop at the last reply reaching the output
  limit; Modulator's output-limit continuation did not recover them before it announced the
  build stopped, so self-review ran on 2/10. A larger maxTokens would exercise the mechanism
  properly.
- The requirement->test checklist requirement was delivered as a static appended system
  prompt (the frozen specs are too short to trigger Modulator's Requirements-to-Test Matrix
  gate); its 1/10 compliance measures a prompt rule, not Modulator's matrix engine.
- Modulator's Pi support was not developer-tested on Windows; here it loaded and ran, with
  backslash paths in its state folder. Its `modulator` CLI was not linked; Pi loaded the
  extension directly from the installed package.
- Token counts include prompt-cache hits (cached prompt tokens), matching API input billing;
  the model used temperature 0 with Pi's default tool loop and a shared llama-server prompt
  cache.

## Reproduce

```sh
# one-time install (recorded above)
npm install -g @earendil-works/pi-coding-agent@1.12.0
pi install git:github.com/PathGuided/modulator
# server (staged model and b13917 build)
llama-server -m D:/models/qwen3-coder-30b/Qwen3-Coder-30B-A3B-Instruct.i1-IQ4_XS.gguf \
  -ngl 99 -ncmoe 28 -c 16384 -fa on -t 16 --jinja --metrics --port 8090
# ablation and summary
python results/modulator-ablation/runner.py --tasks all --arms plain,modulator
python results/modulator-ablation/summary.py
```

## Checks run after the last edit

```sh
python tools/gate-modulator-ablation.py   # exit 0
python tools/check-docs.py --root .       # exit 0
```
