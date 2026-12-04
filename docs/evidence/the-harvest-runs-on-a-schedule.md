# Evidence — the-harvest-runs-on-a-schedule (2026-12-04)

Task: register `omp-watch-later-harvest` so the Watch Later harvest runs daily at **02:40** from a cookies **file**, with no
browser open, and prove it by querying Windows rather than by intent.

Machine: Windows 10.0.26300, shell `powershell -NoProfile`, `python` = `C:\Program Files\Python311\python.exe` (3.11.9),
`yt-dlp` = `C:\Users\kevin\AppData\Roaming\Python\Python311\Scripts\yt-dlp.exe`. Session is **not** elevated
(`IsInRole(Administrator)` = `False`).

## 1. The acceptance query, run

```
> powershell -NoProfile -Command "schtasks /Query /TN omp-watch-later-harvest /FO LIST"

Folder: \
HostName:      DARKTEXAS
TaskName:      \omp-watch-later-harvest
Next Run Time: 12/5/2026 2:40:00 AM
Status:        Ready
Logon Mode:    Interactive only
```

It names the task and the **2:40:00 AM** run. `/FO LIST` does **not** carry the action — that is `/V`'s `Task To Run`, which
the script asserts separately:

```
> schtasks /Query /TN omp-watch-later-harvest /FO LIST /V      (filtered to the fields under test)

TaskName:      \omp-watch-later-harvest
Next Run Time: 12/5/2026 2:40:00 AM
Status:        Ready
Logon Mode:    Interactive only
Last Run Time: 12/4/2026 1:35:17 PM
Last Result:   1
Task To Run:   C:\windows\System32\cmd.exe /c ""C:\Program Files\Python311\python.exe" "C:\Users\kevin\harness-lab\
               tools\watch-later-harvest\harvest.py" --cookies-file "C:\Users\kevin\AppData\Local\omp\watch-later\
               cookies.txt" --limit 40 --zip-dir "C:\Users\kevin\Downloads" >> "C:\Users\kevin\AppData\Local\omp\
               watch-later\harvest.log" 2>&1"
Start In:      C:\Users\kevin\harness-lab\tools\watch-later-harvest
Run As User:   kevin
Schedule Type: Daily
Start Time:    2:40:00 AM
```

So the two halves of the acceptance are in two fields of two queries: **name + 2:40 trigger** in `/FO LIST`, **the harvest
command with `--cookies-file`** in `/FO LIST /V`. Stated plainly rather than papered over.

The settings that `/V` does not print, from `/Query /XML` (account SID redacted — it is a credential-shaped identifier and
this repository has rewritten history once to remove one):

```
<StartBoundary>2026-12-04T02:40:00</StartBoundary>
<DaysInterval>1</DaysInterval>
<UserId> (one account SID, redacted) </UserId>
<LogonType>InteractiveToken</LogonType>
<DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
<ExecutionTimeLimit>PT1H</ExecutionTimeLimit>
<MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
<StartWhenAvailable>true</StartWhenAvailable>
<RunOnlyIfNetworkAvailable>true</RunOnlyIfNetworkAvailable>
```

`StartWhenAvailable` true is the reason the task is registered from XML: `schtasks /Create /SC DAILY` cannot express it, and
without it a 02:40 start missed by sleep is simply lost.

## 2. Registration asserted, not assumed

The verifier, pointed at four planted defects (no task store touched, no network):

```
$ powershell -NoProfile -File scripts/register-harvest-task.ps1 -SelfTest
selftest: a correct registration raises 0 problem(s)
  ok   trigger moved to 03:10 -> the trigger starts at 2026-12-04T03:10:00, not 02:40
  ok   --cookies-file replaced by a browser source -> the registered command carries no --cookies-file
  ok   StartWhenAvailable turned off -> StartWhenAvailable is 'false'
  ok   the action is not cmd.exe -> the action is C:\windows\System32\python.exe, not cmd.exe
selftest: ok - the correct document passes and each defect is refused by name
EXIT=0
```

`scripts/register-harvest-task.ps1` builds the command once, writes the task from XML, then **reads it back** —
`/Query /XML` for the trigger, the action and `StartWhenAvailable`, `/FO LIST` for the name and the clock — and exits
non-zero naming any mismatch. Its own run (re-run after the verifier was refactored, i.e. this is the final script):

```
$ powershell -NoProfile -File scripts/register-harvest-task.ps1 -ImportCookies C:/Users/kevin/Downloads/cookies.txt
cookies: imported C:/Users/kevin/Downloads/cookies.txt -> C:\Users\kevin\AppData\Local\omp\watch-later\cookies.txt (8 cookie(s), 0 authentication cookie(s))
cookies: WARNING - no SID/__Secure-*-PSID/SAPISID cookie in this jar. Watch Later is a private playlist, so yt-dlp reads an anonymous jar as "The playlist does not exist" (measured 2026-12-04, exit 1 in 1 s). Re-export while logged in.
task: omp-watch-later-harvest daily at 02:40
python: C:\Program Files\Python311\python.exe
command: C:\windows\System32\cmd.exe /c ""C:\Program Files\Python311\python.exe" "C:\Users\kevin\harness-lab\tools\watch-later-harvest\harvest.py" --cookies-file "C:\Users\kevin\AppData\Local\omp\watch-later\cookies.txt" --limit 40 --zip-dir "C:\Users\kevin\Downloads" >> "C:\Users\kevin\AppData\Local\omp\watch-later\harvest.log" 2>&1"
registered: SUCCESS: The scheduled task "omp-watch-later-harvest" has successfully been created.
verified: trigger 2026-12-04T02:40:00, StartWhenAvailable true, action /c ""C:\Program Files\Python311\python.exe" ...
verified: /FO LIST names the task and its 02:40 run; the registered action carries --cookies-file
EXIT=0
```

## 3. The task ran, under the scheduler, end to end

```
> schtasks /Run /TN omp-watch-later-harvest
SUCCESS: Attempted to run the scheduled task "omp-watch-later-harvest".

> cat %LOCALAPPDATA%\omp\watch-later\harvest.log
ERROR: [youtube:tab] WL: YouTube said: The playlist does not exist.

yt-dlp failed: --flat-playlist --playlist-items

> schtasks /Query /TN omp-watch-later-harvest /FO LIST /V   ->   Last Run Time: 12/4/2026 1:35:17 PM   Last Result: 1
```

This is the proof that matters for "unattended": cmd.exe, the interpreter path, the quoting, `harvest.py`, `--cookies-file`
and the log redirect all work **when Windows starts the task**, with no console, no shell profile and no browser involved.
`Last Result 1` is the harvest's own exit code, not a scheduler failure (a task that never ran reads `0x41303`
`SCHED_S_TASK_HAS_NOT_RUN` = `267011`, which is what `/V` showed before the forced run).

## 4. Why the run failed, measured twice

The jar at `Downloads\cookies.txt` holds **8 cookies, all for `.youtube.com`, and 0 with an authentication name**
(`SID`, `__Secure-1PSID`, `__Secure-3PSID`, `SAPISID`, `__Secure-1PAPISID`, `__Secure-3PAPISID`, `LOGIN_INFO` — counted by
name only; no value was read).

Direct, outside the scheduler:

```
$ python harvest.py --list-only --limit 5 --cookies-file C:/Users/kevin/Downloads/cookies.txt
ERROR: [youtube:tab] WL: YouTube said: The playlist does not exist.
yt-dlp failed: --flat-playlist --playlist-items
exit=1 seconds=1
```

Through the task's own command string (`-Preflight`, which swaps `--list-only` in and keeps the rest identical):

```
preflight: cmd /c "C:\Program Files\Python311\python.exe" "...\harvest.py" --cookies-file "...\cookies.txt" --limit 1 --list-only
  ERROR: [youtube:tab] WL: YouTube said: The playlist does not exist.
preflight: exit 1
preflight: the registration is correct and the harvest is not - the cookies file is the cause, not the schedule
EXIT=3
```

**The diagnostic worth keeping:** an anonymous jar does not report "login required" — yt-dlp reports *"the playlist does
not exist"*, which is the message a person would act on by assuming their Watch Later was deleted. Hence the registration
script's name-count warning, and this paragraph.

The three cookie sources and their measured outcome (harness-lab `tools/watch-later-harvest/README.md`, same day, same
machine — cited, not re-run here beyond the `--cookies-file` arm above): `--cookies-from-browser chrome` fails while
Chrome runs (11 `chrome.exe` processes survived the window close, "Could not copy Chrome cookie database"); a copied
profile works only with no browser process holding the file, and `robocopy /B` was refused without elevation; Firefox's DB is
readable while running but held no YouTube session. On Chrome 158, App-Bound Encryption makes `--cookies-file` the only form
that can decrypt at all.

## 5. The repository's docs gate — measured, and not mine to add

The acceptance also names `python tools/check-docs.py --root .`. That file **does not exist in this repository**
(`git ls-files tools/` = `daily-news-scan.cmd`, `evidence-size.py`, `start-lab-session.cmd`, `verify-scan.ps1`), while
`harness-lab/devloop.json` names exactly it as this project's `test`, so the loop's own gate cannot go green for **any**
row here:

```
$ python tools/check-docs.py --root .
python: can't open file '...\the-harvest-runs-on-a-schedule\tools\check-docs.py': [Errno 2] No such file or directory
EXIT=2
```

The same check, run with the canonical file that exists, against this repository's tree — i.e. **the docs actually pass
the gate, only the copy is missing**:

```
$ python C:/Users/kevin/harness-lab/tools/check-docs.py --root .
check-docs: 203 markdown file(s) under C:\Users\kevin\local-llm-lab-work\the-harvest-runs-on-a-schedule
check-docs: ok
EXIT=0
```

Adding the file from this branch was rejected on purpose, not overlooked: the driver judges the branch's changed paths
against **the row's declaration read from the trunk at claim time** (`run-plan.ps1` line 3041 `$task = Claim-Task`,
line 3330 `Get-ScopeStrays $task`), so a third path in this branch is "outside the declaration" by construction — the row's
`files` are `scripts/register-harvest-task.ps1` and `docs/WATCH-LATER-HARVEST-2026-12-04.md`. The fix is a row of its own,
filed as `docs/rows/the-docs-gate-is-vendored-into-the-repo.json`.

Both gates pass on this tree without it, which is why the filed row is a vendoring task and not a repair:

```
$ python C:/Users/kevin/harness-lab/tools/check-docs.py --root .
check-docs: 205 markdown file(s) ... check-docs: ok                                   EXIT=0

$ git show 67bee85:tools/check-docs.py > %TEMP%\future-check-docs.py
$ python %TEMP%\future-check-docs.py --root .
ok the-docs-gate-is-vendored-into-the-repo        pending  files=1
ok the-harvest-runs-on-a-schedule                 pending  files=2
ok the-kld-harness-exists-and-selftests           pending  files=1
ok the-repeats-protocol-is-a-script               pending  files=1
ok the-task-set-is-per-repo-tasks-with-acceptance pending  files=2
note: docs/PLAN.json absent (git-ignored): index check skipped
OK 5 row(s)                                                                          EXIT=0
```

The second run is the row-aware gate that a sibling branch holds (commit `67bee85`, 282 lines, seven checks with a
15-case `--selftest`), pointed at this tree: it accepts the row filed here and this row's declaration, so the vendoring row
does not create work for itself.

## 6. What is not measured

- **A successful harvest.** It needs an authenticated `cookies.txt` — the one action left to Kevin (export while logged in,
  then `-ImportCookies`). Everything downstream of the jar is proven above.
- **The 02:40 firing itself** — the first one is 2026-12-05 02:40, after this branch. What is proven is the trigger's
  registered time, `StartWhenAvailable`, and that a forced run executes the registered command.
- **`-AsSystem`** (a task that runs whether or not anyone is logged on) — needs an elevated shell; this session is not
  elevated and the switch refuses rather than silently registering an interactive task under that name.
