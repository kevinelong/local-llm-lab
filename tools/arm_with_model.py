#!/usr/bin/env python3
"""arm_with_model.py - run an agent command and report the model it actually used.

Why: omp prints its model in its JSON stream, so every omp row carried `usage.model`. codex does not - its stream has
usage but no model - so a "matched pair" had one side's tier *observed* and the other side's *configured*. codex does
record the truth per run, in ~/.codex/sessions/<year>/<month>/<day>/rollout-*.jsonl under session_meta.payload.model.
This wrapper runs the arm, finds the rollout written during the run, and appends one synthetic event to stdout:

    {"type": "turn_end", "message": {"model": "<id>", "usage": null}}

harness_swap.parse_usage already reads turn_end for the model, so a row produced through this wrapper carries the model
the arm reported, whatever the agent happens to print.

Usage:
  python tools/arm_with_model.py --sessions C:/Users/kevin/.codex/sessions -- <command> [args...]
  python tools/arm_with_model.py --selftest
Exit code is the wrapped command's.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time


def newest_rollout(sessions_root, since):
    best = None
    best_mtime = 0.0
    for dirpath, _dirnames, filenames in os.walk(sessions_root):
        for name in filenames:
            if not (name.startswith('rollout-') and name.endswith('.jsonl')):
                continue
            path = os.path.join(dirpath, name)
            try:
                mtime = os.path.getmtime(path)
            except OSError:
                continue
            if mtime >= since - 2.0 and mtime > best_mtime:
                best, best_mtime = path, mtime
    return best


def model_from_rollout(path):
    with open(path, encoding='utf-8', errors='replace') as fh:
        for line in fh:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            payload = rec.get('payload') or {}
            model = payload.get('model') or payload.get('model_name')
            provider = payload.get('model_provider') or payload.get('provider')
            if model:
                return model, provider
            # session_meta may omit it; the first record carrying a model wins, whatever its type
    return None, None


def run(argv, sessions_root, prompt=None):
    started = time.time()
    if sys.platform == 'win32' and argv and not os.path.isabs(argv[0]):
        # a .cmd shim reaches the OS only through a shell
        line = ' '.join('"' + a.replace('"', '\\"') + '"' if (' ' in a or '"' in a) else a for a in argv)
        proc = subprocess.run(['cmd.exe', '/d', '/c', line], capture_output=True, text=True, input=prompt)
    else:
        proc = subprocess.run(argv, capture_output=True, text=True, input=prompt)
    out, err = proc.stdout or '', proc.stderr or ''
    model = provider = None
    if sessions_root and os.path.isdir(sessions_root):
        rollout = newest_rollout(sessions_root, started)
        if rollout:
            model, provider = model_from_rollout(rollout)
    sys.stdout.write(out)
    if err:
        sys.stderr.write(err)
    if model:
        event = {"type": "turn_end", "message": {"model": model, "usage": None}}
        if provider:
            event["message"]["provider"] = provider
        sys.stdout.write(json.dumps(event) + "\n")
        sys.stdout.flush()
    return proc.returncode


def selftest():
    tmp = tempfile.mkdtemp(prefix='arm-model-selftest-')
    day = os.path.join(tmp, 'sessions', '2026', '12', '12')
    os.makedirs(day)
    rollout = os.path.join(day, 'rollout-2026-12-12T10-00-00-test.jsonl')
    with open(rollout, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(json.dumps({"type": "session_meta",
                             "payload": {"model": "deepseek/deepseek-v4-flash",
                                         "model_provider": "openai"}}) + '\n')
    argv = [sys.executable, '-c', 'print("hello-from-arm")']
    import io as _io
    buf_out, buf_err = _io.StringIO(), _io.StringIO()
    real_out, real_err = sys.stdout, sys.stderr
    sys.stdout, sys.stderr = buf_out, buf_err
    try:
        rc = run(argv, os.path.join(tmp, 'sessions'))
    finally:
        sys.stdout, sys.stderr = real_out, real_err
    out = buf_out.getvalue()
    ok = True
    if rc != 0 or 'hello-from-arm' not in out:
        print('SELFTEST FAIL: the wrapped command output was not passed through'); ok = False
    models = [json.loads(line)['message']['model'] for line in out.splitlines()
              if line.startswith('{') and '"turn_end"' in line]
    if models != ['deepseek/deepseek-v4-flash']:
        print('SELFTEST FAIL: the model was not reported from the rollout (got %r)' % (models,)); ok = False
    # the prompt reaches the command on stdin, not the command line
    import io as _io2
    buf = _io2.StringIO()
    real_out = sys.stdout
    sys.stdout = buf
    try:
        run([sys.executable, '-c', 'import sys; print("got:" + sys.stdin.read().strip())'], None, 'hello stdin')
    finally:
        sys.stdout = real_out
    if 'got:hello stdin' not in buf.getvalue():
        print('SELFTEST FAIL: the prompt did not reach the command on stdin'); ok = False

    # no rollout for this run -> no invented model
    real_out = sys.stdout
    sys.stdout = buf_out = _io.StringIO()
    try:
        run([sys.executable, '-c', 'print("bare")'], os.path.join(tmp, 'missing'))
    finally:
        sys.stdout = real_out
    if '"turn_end"' in buf_out.getvalue():
        print('SELFTEST FAIL: a model was invented when no rollout existed'); ok = False
    print('SELFTEST OK: model read from the rollout, command output preserved, nothing invented without a record'
          if ok else 'SELFTEST FAILED')
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sessions', default='')
    ap.add_argument('--prompt', default=None,
                    help='feed this to the command on stdin instead of the command line (no shell quoting)')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('rest', nargs=argparse.REMAINDER)
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    rest = a.rest
    if rest and rest[0] == '--':
        rest = rest[1:]
    if not rest:
        print('need -- <command> [args...]', file=sys.stderr)
        return 2
    return run(rest, a.sessions, a.prompt)


if __name__ == '__main__':
    sys.exit(main())
