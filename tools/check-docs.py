#!/usr/bin/env python3
"""Cheap, honest repository gate: docs are readable, dated where they must be, and never left conflicted.

Built 2026-12-04 because local-llm-lab and harness-lab had no gate at all, and the plan loop refuses to drive a repository
whose gate does not pass (docs/PLAN-WORKERS-2026-12-04.md). It checks only what a machine can check:

  1. every *.md under --root parses as UTF-8 and contains no merge-conflict markers;
  2. a state note (CONTINUE-HERE.md or STATE.md, when present) carries at least one YYYY-MM-DD date;
  3. no file under docs/ is empty.

Exit 0 when all hold; 1 otherwise, naming each failure.
"""
import argparse, os, re, sys

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--root', default=os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    problems = []
    md = []
    for base, _, files in os.walk(root):
        if '.git' in base or 'node_modules' in base:
            continue
        for f in files:
            if f.lower().endswith('.md'):
                md.append(os.path.join(base, f))
    for p in md:
        rel = os.path.relpath(p, root)
        try:
            text = open(p, encoding='utf-8').read()
        except UnicodeDecodeError as e:
            problems.append('%s: not UTF-8 (%s)' % (rel, e)); continue
        for marker in ('<<<<<<<', '>>>>>>>'):
            if marker in text:
                problems.append('%s: merge-conflict marker %s' % (rel, marker))
        if rel.startswith('docs' + os.sep) and not text.strip():
            problems.append('%s: empty document' % rel)
    for name in ('CONTINUE-HERE.md', 'STATE.md'):
        p = os.path.join(root, name)
        if os.path.exists(p) and not re.search(r'\b20\d\d-\d\d-\d\d\b', open(p, encoding='utf-8', errors='replace').read()):
            problems.append('%s: no YYYY-MM-DD date' % name)
    print('check-docs: %d markdown file(s) under %s' % (len(md), root))
    for p in problems:
        print('  FAIL ' + p)
    if problems:
        sys.exit(1)
    print('check-docs: ok')

if __name__ == '__main__':
    main()
