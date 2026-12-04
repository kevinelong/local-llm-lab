# The Watch Later harvest runs at 02:40, from a cookies file, with no browser open (2026-12-04)

The harvest itself lives in `harness-lab/tools/watch-later-harvest/harvest.py` (list the playlist in date-added order, diff
it against a manifest of everything ever harvested, fetch captions only for the new videos, zip them to `Downloads`). This
note covers the part that makes it run unattended, which is **not** the script: it is the cookie source and the schedule.

Registered by `scripts/register-harvest-task.ps1`. Evidence for every number here: `docs/evidence/the-harvest-runs-on-a-schedule.md`.

## The task

```
TaskName:      \omp-watch-later-harvest
Schedule Type: Daily           Start Time: 2:40:00 AM
Next Run Time: 12/5/2026 2:40:00 AM
Status:        Ready           Logon Mode: Interactive only
Task To Run:   C:\windows\System32\cmd.exe /c ""C:\Program Files\Python311\python.exe"
               "C:\Users\kevin\harness-lab\tools\watch-later-harvest\harvest.py"
               --cookies-file "C:\Users\kevin\AppData\Local\omp\watch-later\cookies.txt"
               --limit 40 --zip-dir "C:\Users\kevin\Downloads"
               >> "C:\Users\kevin\AppData\Local\omp\watch-later\harvest.log" 2>&1"
```

Register, re-register (idempotent, `-F`), print, preflight or remove:

```powershell
powershell -NoProfile -File scripts/register-harvest-task.ps1 -DryRun      # the command and the XML, changes nothing
powershell -NoProfile -File scripts/register-harvest-task.ps1 -SelfTest    # the verifier, pointed at four planted defects
powershell -NoProfile -File scripts/register-harvest-task.ps1              # register, then verify by query
powershell -NoProfile -File scripts/register-harvest-task.ps1 -Preflight   # register, then one --list-only through the same string
powershell -NoProfile -File scripts/register-harvest-task.ps1 -Unregister
```

Exit codes, kept apart on purpose: **0** registered and read back as declared; **1** the task does not read back as
declared (trigger, action or `StartWhenAvailable` wrong); **3** registered correctly, and the harvest failed in
`-Preflight` — a cookies problem, not a schedule one. Folding 3 into 1 is how "my task is broken" and "my jar is stale"
become one ticket.

Registered from XML rather than `schtasks /Create /SC DAILY` for two settings that command line cannot express:
**`StartWhenAvailable` true** (a 02:40 start missed because the machine slept runs at wake instead of being lost) and the
battery gate off. `MultipleInstancesPolicy` is `IgnoreNew`, `ExecutionTimeLimit` `PT1H`, `RunOnlyIfNetworkAvailable` true.

## Why a cookies file, and why the jar must be authenticated

Watch Later is private, so yt-dlp needs a logged-in cookie jar. Three sources were tried on 2026-12-04, and only one
survives a schedule with nobody at the keyboard:

| source | what happens |
|---|---|
| `--cookies-from-browser chrome` | **fails while Chrome runs** — the cookie DB is locked exclusively ("Could not copy Chrome cookie database"); closing the windows is not enough, 11 `chrome.exe` remained |
| a copied profile dir (`Local State` + `Default/Network/Cookies`) | works **only** when no browser process holds the file; `robocopy /B` needs elevation, refused |
| **`--cookies-file cookies.txt`** | **the only form that works with no browser open, no desktop and no prompt** — and on Chrome 158 the only one that works at all, because App-Bound Encryption stops yt-dlp decrypting a Chrome jar |

The schedule therefore uses `--cookies-file` against one fixed path:
`%LOCALAPPDATA%\omp\watch-later\cookies.txt` (outside the repository, and the neighbouring `manifest.json` is the viewing
history — deliberately not in git). A fresh export lands wherever the browser puts it, so the script imports it:

```powershell
powershell -NoProfile -File scripts/register-harvest-task.ps1 -ImportCookies C:\Users\kevin\Downloads\cookies.txt
```

**The one action this cannot do for itself:** the jar must be exported **while logged in to YouTube**. Today's export has
**8 cookies and 0 authentication cookies** (no `SID` / `__Secure-*-PSID` / `SAPISID`), and an anonymous jar makes yt-dlp
report `YouTube said: The playlist does not exist` — exit 1 in **1 s**, measured. That message reads like the playlist was
deleted; it means the jar is anonymous. The script counts cookie **names** on every registration and warns by name rather
than letting the schedule fail quietly for a week. It never reads or prints a cookie value.

## What a run does, and how to read it

Each run appends to `%LOCALAPPDATA%\omp\watch-later\harvest.log`: `playlist items N, known M, new K`, one line per new
video, then either `nothing to zip` or the zip's path in `Downloads`. State is
`%LOCALAPPDATA%\omp\watch-later\manifest.json` — every video ever harvested with the date first seen — so a run is a set
difference, not filename archaeology.

`-limit 40` reads playlist items 1-40, i.e. the last ~40 videos added to Watch Later. Watch Later is ordered by date
added, so the newest additions are always inside the window; a month with more than 40 additions leaves the tail for a
higher `-Limit`, and nothing is lost because the manifest is the authority.

## Proving it, without waiting for 02:40

```powershell
schtasks /Query /TN omp-watch-later-harvest /FO LIST        # the task, and Next Run Time ... 2:40:00 AM
schtasks /Query /TN omp-watch-later-harvest /FO LIST /V     # .. and "Task To Run", the command with --cookies-file
schtasks /Run  /TN omp-watch-later-harvest                  # run it now; the log says what the jar could see
```

`/FO LIST` alone shows the task's name, its next **2:40:00 AM** run and its status; the command line is `/V`'s
`Task To Run` field, and the settings are in `/Query /XML`. `scripts/register-harvest-task.ps1` asserts all three itself
after registering — it reads the task back from Windows and exits non-zero when the trigger, the action or
`StartWhenAvailable` differs from what it just wrote, so a registration is never assumed. `-SelfTest` points that same
verifier at one correct document and four wrong ones (trigger moved to 03:10, `--cookies-file` replaced by a browser
source, `StartWhenAvailable` off, an action that is not `cmd.exe`) and requires each to be refused **by name** — a verifier
only ever seen to pass is indistinguishable from one that cannot fail.

A forced run on 2026-12-04 (`schtasks /Run`) proves the whole wiring end to end: `Last Result 1`, `Last Run Time
12/4/2026 1:35:17 PM`, and the log holding exactly the cookie error — i.e. cmd, the interpreter path, the quoting, the
harvest script and the redirect all work, and the jar is the only thing left.
