# the-harvest-runs-on-a-schedule

The Watch Later harvest is a scheduled task, not a thing someone remembers. Measured 2026-12-11:

```
schtasks /Query /TN omp-watch-later-harvest /FO LIST /V
TaskName:  \omp-watch-later-harvest
Task To Run: C:\Users\kevin\AppData\Local\omp\watch-later\harvest.cmd
Schedule Type: Daily
Start Time: 2:40:00 AM
Scheduled Task State: Enabled
```

`harvest.cmd` runs two arms in order, and both are named in the file:

1. `--lister browser --limit 40 --comments all --zip-dir C:\Users\kevin\Downloads` - the agent-owned browser
   profile (the arm that worked on 2026-12-11 after `browser.py --login`);
2. on failure, `--lister ytdlp --cookies-file C:\Users\kevin\AppData\Local\omp\watch-later\cookies.txt ...` -
   the exported cookie jar, which is what the 02:40 task can use without a browser.

The 2026-12-10 failure is the reason the row exists: the task fired at 02:40:11, the cookie arm was refused
(`COOKIES-EXPIRED.txt`), and it wrote a named marker instead of failing silently. Re-run on 2026-12-11 with the
profile signed in: 22 new items, 9 transcripts, 22 comment sets, bundle `Downloads\watch-later-transcripts-2026-12-10.zip`.
A schedule that can run unattended **and** says when its credentials are stale is the deliverable.
