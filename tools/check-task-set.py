#!/usr/bin/env python3
"""Gate the coding task set: ten to fifteen real tasks, each with a command that decides it.

Why this file exists. Every quality number the lab owns is knowledge-shaped (the 414-check suite, the 1,100-item
knowledge set, the coding batteries), so "which model codes better" has no answer here: nothing we hold is a
repository task with an acceptance command, and nothing measures a harness swap. This checker holds a set of tasks
that are real work in our own repositories, each pointed at the file that states the work and at the one command
that turns the work from claimed to decided.

A task names a repository, not a checkout. When the named path and this file's own tree are two checkouts of the same
repository - which is what a git worktree is - the command runs in this file's tree, because the gate is the
repository's, not one directory's. That rule is why the set stays valid while it is being written: the file a task
gates arrives on the same branch that declares it.

Two modes, and the difference is the whole point:

    python tools/check-task-set.py            run every acceptance command in its own repository, report PASS/FAIL
    python tools/check-task-set.py --dry      validate the set and resolve each command; run NOTHING

--dry is what the row's acceptance names, because a set that can only be checked by running twelve commands is a
set nobody checks while editing it. --dry is not a formality: it refuses a task whose repository is gone, whose
task file does not exist, whose acceptance is empty, and whose command names a program we do not run or a script
file that is not there. Those are the four ways a task silently stops gating anything.

Exit 0 = the set is valid (--dry) or every command passed (run). Exit 1 = a named failure, one line each.
Exit 2 = the set itself is wrong (fewer than ten tasks, more than fifteen, a task file outside tasks/).

    python tools/check-task-set.py --only micro-bom-arithmetic
    python tools/check-task-set.py --timeout 60 --json logs/task-set.json
"""
import argparse
import json
import os
import re
import shlex
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
TASKS = os.path.join(ROOT, 'tasks')

MIN_TASKS = 10
MAX_TASKS = 15

# Programs a task may gate on. A short list on purpose: every entry is something this lab already runs unattended,
# and an unknown first token is how a command rots into something a click is needed for.
PROGRAMS = {
    'python', 'python3', 'py', 'node', 'npm', 'npx', 'powershell', 'pwsh',
    'cargo', 'go', 'dotnet', 'bash', 'sh', 'pytest', 'uv', 'just',
}

# A token that looks like a script file is resolved against the repository. This is the static half of "runnable":
# the command may still fail, but it will not fail because the file was renamed and nobody noticed.
SCRIPT_EXTS = ('.py', '.ps1', '.sh', '.js', '.mjs', '.cjs', '.toml', '.csproj', '.json')

REQUIRED = ('id', 'repo', 'task', 'acceptance', 'why')
ID_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')


def tokens(command):
    """Split without touching backslashes, so a Windows path survives quoting."""
    try:
        return shlex.split(command, posix=False)
    except ValueError:
        return command.split()


def strip_quotes(t):
    if len(t) >= 2 and t[0] == t[-1] and t[0] in '"\'':
        return t[1:-1]
    return t


def common_dir(path):
    """The repository a path is a checkout of, or None. Two worktrees of one repository share this."""
    if not os.path.isdir(path):
        return None
    try:
        p = subprocess.run(['git', '-C', path, 'rev-parse', '--git-common-dir'],
                           stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=30)
        raw = p.stdout.decode('utf-8', 'replace').strip()
    except (OSError, subprocess.SubprocessError):
        return None
    if p.returncode != 0 or not raw:
        return None
    return os.path.realpath(os.path.join(path, raw))


def checkout_of(repo):
    """Where a task's command runs. Same repository as this tree, but a different checkout -> this tree."""
    if os.path.realpath(repo) == os.path.realpath(ROOT):
        return repo
    here = common_dir(ROOT)
    there = common_dir(repo)
    if here and there and here == there:
        return ROOT
    return repo


def load(root):
    """Every task file in tasks/, sorted by id. Returns (tasks, problems)."""
    problems = []
    tasks = []
    if not os.path.isdir(root):
        return [], ['tasks/ is missing at %s' % root]
    for name in sorted(os.listdir(root)):
        if not name.endswith('.json'):
            continue
        path = os.path.join(root, name)
        rel = os.path.relpath(path, os.path.dirname(root))
        try:
            with open(path, encoding='utf-8') as f:
                data = json.load(f)
        except (OSError, ValueError) as e:
            problems.append('%s: not readable JSON (%s)' % (rel, e))
            continue
        if not isinstance(data, dict):
            problems.append('%s: not a JSON object' % rel)
            continue
        missing = [k for k in REQUIRED if not str(data.get(k, '')).strip()]
        if missing:
            problems.append('%s: missing %s' % (rel, ', '.join(missing)))
            continue
        if data['id'] != os.path.splitext(name)[0]:
            problems.append('%s: id %r does not match the file name' % (rel, data['id']))
            continue
        if not ID_RE.match(data['id']):
            problems.append('%s: id is not lowercase-hyphen' % rel)
            continue
        data['_path'] = rel
        tasks.append(data)
    return tasks, problems


def check(task):
    """Validate one task against the disk. Returns a list of problems, empty when it could gate something."""
    bad = []
    where = task['_path']

    repo = os.path.abspath(os.path.expanduser(task['repo']))
    if not os.path.isabs(task['repo']):
        bad.append('%s: repo is not an absolute path (%s)' % (where, task['repo']))
    if not os.path.isdir(repo):
        bad.append('%s: repository does not exist (%s)' % (where, repo))
        return bad
    if not os.path.exists(os.path.join(repo, '.git')):
        bad.append('%s: %s is not a git repository' % (where, repo))
    work = checkout_of(repo)

    rel_task = strip_quotes(task['task'])
    if os.path.isabs(rel_task):
        bad.append('%s: task file must be relative to the repository (%s)' % (where, rel_task))
    elif '..' in rel_task.replace('\\', '/').split('/'):
        bad.append('%s: task file climbs out of the repository (%s)' % (where, rel_task))
    elif not os.path.isfile(os.path.join(work, rel_task)):
        bad.append('%s: task file is missing (%s)' % (where, os.path.join(work, rel_task)))

    command = task['acceptance'].strip()
    toks = [strip_quotes(t) for t in tokens(command)]
    if not toks:
        bad.append('%s: acceptance is empty' % where)
        return bad
    if os.path.basename(toks[0]).lower() not in PROGRAMS:
        bad.append('%s: acceptance starts with %r, which is not a program we run unattended (%s)'
                   % (where, toks[0], ', '.join(sorted(PROGRAMS))))
    for i, t in enumerate(toks[1:], start=1):
        if t.startswith('-') or any(c in t for c in '<>|'):
            continue
        if not t.lower().endswith(SCRIPT_EXTS):
            continue
        if os.path.isabs(t):
            continue
        if not os.path.exists(os.path.join(work, t.replace('/', os.sep))):
            bad.append('%s: acceptance names %s, which is not in %s' % (where, t, work))
    return bad


def run(task, timeout):
    repo = checkout_of(os.path.abspath(os.path.expanduser(task['repo'])))
    command = task['acceptance']
    started = time.time()
    try:
        p = subprocess.run(command, cwd=repo, shell=True, timeout=timeout,
                           stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        out = p.stdout.decode('utf-8', 'replace').strip().splitlines()
        code = p.returncode
    except subprocess.TimeoutExpired as e:
        out = (e.output or b'').decode('utf-8', 'replace').strip().splitlines()
        out.append('timeout after %ss' % timeout)
        code = -9
    except OSError as e:
        out = ['could not start: %s' % e]
        code = -1
    return code, out, round(time.time() - started, 1)


def main():
    ap = argparse.ArgumentParser(description='Gate the lab coding task set.')
    ap.add_argument('--dry', action='store_true', help='validate and resolve every command, run none')
    ap.add_argument('--only', help='run just this task id')
    ap.add_argument('--timeout', type=int, default=600, help='per-command seconds (default 600)')
    ap.add_argument('--json', dest='json_path', help='write the per-task result to this file')
    ap.add_argument('--tasks', default=TASKS, help='the task directory to check (default tasks/)')
    a = ap.parse_args()

    where = a.tasks if os.path.isabs(a.tasks) else os.path.join(ROOT, a.tasks)
    tasks, problems = load(where)
    print('check-task-set: %d task(s) in %s' % (len(tasks), where))

    if len(tasks) < MIN_TASKS:
        problems.append('the set holds %d task(s); at least %d are required' % (len(tasks), MIN_TASKS))
    if len(tasks) > MAX_TASKS:
        problems.append('the set holds %d task(s); at most %d is the declared range' % (len(tasks), MAX_TASKS))

    seen = {}
    for t in tasks:
        bad = check(t)
        problems.extend(bad)
        key = (os.path.normcase(os.path.abspath(t['repo'])), t['acceptance'].strip())
        if key in seen:
            problems.append('%s: same repository and command as %s' % (t['_path'], seen[key]))
        seen[key] = t['_path']

    if a.only:
        tasks = [t for t in tasks if t['id'] == a.only]
        if not tasks:
            print('  FAIL no task with id %r' % a.only)
            return 2

    if problems:
        for p in problems:
            print('  FAIL ' + p)
        print('check-task-set: %d problem(s)' % len(problems))
        return 1 if not a.dry else 2

    if a.dry:
        for t in tasks:
            rel_task = t['task']
            print('  ok  %-38s %s  [%s]' % (t['id'], t['acceptance'], t['repo']))
            print('       task: %s  repo task file: %s' % (t['_path'], os.path.join(t['repo'], rel_task)))
        print('check-task-set: ok - %d task(s) resolve, nothing was run' % len(tasks))
        return 0

    failed = 0
    results = []
    for t in tasks:
        code, out, secs = run(t, a.timeout)
        results.append({'id': t['id'], 'repo': t['repo'], 'acceptance': t['acceptance'],
                        'exit': code, 'seconds': secs})
        try:
            sys.stdout.write(('== %s\n$ %s\n' % (t['id'], t['acceptance'])).encode('utf-8', 'replace').decode('utf-8'))
        except UnicodeError:
            pass
        tail = out[-6:]
        for line in tail:
            print('   ' + line)
        if code == 0:
            print('  PASS  %s  %ss' % (t['id'], secs))
        else:
            print('  FAIL  %s  exit %s  %ss' % (t['id'], code, secs))
            failed += 1
    print('check-task-set: %d passed, %d failed of %d' % (len(tasks) - failed, failed, len(tasks)))
    if a.json_path:
        path = a.json_path if os.path.isabs(a.json_path) else os.path.join(ROOT, a.json_path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({'tasks': results}, f, indent=2)
            f.write('\n')
        print('check-task-set: wrote %s' % os.path.relpath(path, ROOT))
    return 0 if failed == 0 else 1


if __name__ == '__main__':
    sys.exit(main())
