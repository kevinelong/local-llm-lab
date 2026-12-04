# History rewrite: the Windows SID removed (2026-12-04)

**What was published:** four tracked diagnostics captures (`diagnostics/window-watch/…`) carried this machine's Windows
account SID (`S-1-5-21-81752166-1627690132-3033539022-1001`) in a **public** repository.

**What was done:** the value was redacted in the working tree first (`fa80d97`, structure untouched), then removed from
**every commit** by rewriting history. The remote was force-pushed:

| | |
|---|---|
| old `main` | `96a2f98` |
| **new `main`** | **`8b7b733`** |
| old `agent/declaration-2026-11-25` | `74a4831` |
| new `agent/declaration-2026-11-25` | `dd2c337` |
| commits still containing the SID | **0** (`git log --all -S S-1-5-21-8175` is empty) |
| pre-rewrite backup | `C:/Users/kevin/AppData/Local/Temp/local-llm-lab-pre-purge-20261204-121334.bundle` (outside git) |

**Every commit hash in this repository changed.** Any clone made before 2026-12-04 must be re-cloned; pulling from a stale
clone would reintroduce the old objects.

**Caveats, stated because they are true:**
- GitHub may serve the old objects by SHA until its own garbage collection runs; the refs no longer point at them.
- Forks or mirrors of this repo made before today keep the value - they are outside our control.

**How, because the first two attempts failed silently:**
1. `git filter-repo --replace-text` reported success and **did not touch the blob** (valid UTF-8, 55 KB, no NULs; it works on a
   synthetic repo, so the cause is filter-repo's own binary/text classification). A second pass with an explicit
   `--blob-callback` also changed nothing.
2. `git filter-branch --tree-filter` works, but it checks out every commit: 296 commits on `/mnt/c` was several minutes per
   *tens* of commits.
3. **`git filter-branch --index-filter`** rewrote all 296 commits in ~2.5 minutes, touching only the four paths.
4. Every `filter-repo` invocation **removes the `origin` remote**; it has to be re-added before pushing.
5. `pkill -f filter-branch` in the same command line matched and killed the invocation itself (exit 15) - run the rewrite
   from a script file, not from a command line that contains the pattern.
