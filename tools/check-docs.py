#!/usr/bin/env python3
"""check-docs.py - the repository gate every row's acceptance names.

Why this file exists: every row in docs/rows/ ends its acceptance with "python tools/check-docs.py --root . must
exit 0", and C:/Users/kevin/harness-lab/devloop.json names the same command as this project's test. So the gate has
to live here, and it has to be able to fail - a gate nobody has seen fail is indistinguishable from one that cannot.

It checks what a machine can check, in two halves:

  documents (this file)
    1. every *.md under --root parses as UTF-8 and carries no merge-conflict marker;
    2. a state note (CONTINUE-HERE.md or STATE.md, when present) carries at least one YYYY-MM-DD date;
    3. no *.md under docs/ is empty;
    4. there is at least one *.md to read at all - a wrong --root must not pass vacuously.

  rows (tools/check-rows.py, imported rather than copied, so there is one dialect and not two)
    5. docs/rows/ exists; every row parses; id matches the filename; title, acceptance and note are non-empty;
    6. status is pending/done/blocked, and a done row carries docs/evidence/<id>.md;
    7. declared files are repo-relative POSIX paths and never driver bookkeeping (notes/, logs/, docs/PLAN.json);
    8. an acceptance names a command a shell could run;
    9. docs/PLAN.json, when present, indexes exactly these rows with the same acceptances.

A missing tools/check-rows.py is a failure named as such, never a silent skip: the row half is half the gate, and a
skip would make this file look green while enforcing less than its description claims.

Usage:
  python tools/check-docs.py --root .
  python tools/check-docs.py --selftest      plant one defect per check in a temp root, assert each is caught
Exit 0 when every check passes; 1 naming the first failure's file and reason (one line per run, the shape
tools/check-rows.py already uses, so the two halves read the same way).
"""
import argparse
import importlib.util
import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROWS_MODULE = HERE / 'check-rows.py'

STATE_NOTES = ('CONTINUE-HERE.md', 'STATE.md')
DATE = re.compile(r'\b20\d\d-\d\d-\d\d\b')
# Both ends of a conflict marker. '=======' is left out on purpose: it is a legal setext heading rule in markdown.
CONFLICT_MARKERS = ('<<<<<<<', '>>>>>>>')
SKIP_DIRS = ('.git', 'node_modules')


class Failure(AssertionError):
    """One check, one reason, one file named."""


def markdown_files(root):
    found = []
    for base, dirs, files in os.walk(str(root)):
        dirs[:] = [d for d in dirs if d not in SKIP_DIRS]
        for name in files:
            if name.lower().endswith('.md'):
                found.append(Path(base) / name)
    return sorted(found)


def check_documents(root):
    paths = markdown_files(root)
    if not paths:
        raise Failure('%s: no *.md anywhere under it, so this is not the tree the gate is meant to read'
                      % root)
    for path in paths:
        rel = path.relative_to(root)
        try:
            text = path.read_text(encoding='utf-8')
        except UnicodeDecodeError as exc:
            raise Failure('%s: not UTF-8 (%s)' % (rel, exc))
        for marker in CONFLICT_MARKERS:
            if marker in text:
                raise Failure('%s: merge-conflict marker %s' % (rel, marker))
        if rel.parts[0] == 'docs' and not text.strip():
            raise Failure('%s: empty document' % rel)
    for name in STATE_NOTES:
        note = root / name
        if note.is_file() and not DATE.search(note.read_text(encoding='utf-8', errors='replace')):
            raise Failure('%s: no YYYY-MM-DD date' % name)
    return len(paths)


def rows_module():
    if not ROWS_MODULE.is_file():
        raise Failure('%s is missing: the row half of this gate lives there, so this run enforced only the '
                      'document checks every acceptance also names' % ROWS_MODULE)
    spec = importlib.util.spec_from_file_location('check_rows', str(ROWS_MODULE))
    module = importlib.util.module_from_spec(spec)
    # Importing a source file normally drops a __pycache__ beside it, and a gate that writes into the tree it is
    # grading leaves an untracked file behind on every run. The gate reads; it does not write.
    saved, sys.dont_write_bytecode = sys.dont_write_bytecode, True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = saved
    return module


def check_rows(root):
    rows = rows_module()
    try:
        validated, note = rows.run(root)
    except rows.Failure as exc:
        raise Failure(str(exc))
    return len(validated), note


def check_all(root):
    documents = check_documents(root)
    row_count, note = check_rows(root)
    return documents, row_count, note


GOOD_ROW = {
    'id': 'a-good-row',
    'title': 'A row whose acceptance can run',
    'acceptance': 'python tools/check-docs.py --root . must exit 0',
    'note': "the selftest's own baseline row",
    'files': ['tools/check-docs.py'],
    'kind': 'none',
    'size': 'small',
    'budget': 5,
    'origin': 'worker',
    'status': 'pending',
    'position': 1,
}

GOOD_DOC = '# A document\n\nWritten 2026-12-04, and readable.\n'


def good_tree():
    return {
        'docs/index.md': GOOD_DOC,
        'CONTINUE-HERE.md': GOOD_DOC,
        'docs/rows/a-good-row.json': json.dumps(GOOD_ROW, indent=1),
    }


def plant(root, files):
    for rel, content in files.items():
        path = root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(content, bytes):
            path.write_bytes(content)
        else:
            path.write_text(content, encoding='utf-8')


def expect(label, files, expected):
    """Run the whole gate over a planted tree. expected is None when the tree must pass."""
    import tempfile
    with tempfile.TemporaryDirectory(prefix='check-docs-selftest-') as folder:
        root = Path(folder)
        plant(root, files)
        try:
            check_all(root)
        except Failure as exc:
            if expected is None:
                return 'a good tree was rejected: %s' % exc
            if expected not in str(exc):
                return 'expected %r in %r' % (expected, str(exc))
            return None
        return None if expected is None else 'the planted defect %r was accepted' % expected


def expect_missing_rows_module():
    """A gate whose row half silently vanished must fail, not pass on half a check."""
    global ROWS_MODULE
    saved = ROWS_MODULE
    ROWS_MODULE = saved.with_name('check-rows-that-does-not-exist.py')
    try:
        return expect('rows-module-missing', good_tree(), 'is missing')
    finally:
        ROWS_MODULE = saved


def selftest():
    cases = [
        ('good-tree-passes', good_tree(), None),
        ('no-markdown-at-all', {'docs/rows/a-good-row.json': json.dumps(GOOD_ROW, indent=1)},
         'no *.md anywhere'),
        ('not-utf8', dict(good_tree(), **{'docs/latin1.md': b'# caf\xe9 in latin-1\n'}), 'not UTF-8'),
        ('conflict-marker-head', dict(good_tree(), **{'docs/x.md': '# x\n<<<<<<< HEAD\nmine\n'}),
         'merge-conflict marker <<<<<<<'),
        ('conflict-marker-tail', dict(good_tree(), **{'docs/x.md': '# x\ntheirs\n>>>>>>> branch\n'}),
         'merge-conflict marker >>>>>>>'),
        ('empty-doc', dict(good_tree(), **{'docs/empty.md': '  \n\n\t\n'}), 'empty document'),
        ('state-note-undated', dict(good_tree(), **{'CONTINUE-HERE.md': '# Handoff\n\nno date here\n'}),
         'CONTINUE-HERE.md: no YYYY-MM-DD date'),
        ('state-note-md-undated', dict(good_tree(), **{'STATE.md': '# State\n\nundated\n'}),
         'STATE.md: no YYYY-MM-DD date'),
        ('git-dir-is-skipped', dict(good_tree(), **{'.git/conflicted.md': '# x\n<<<<<<< HEAD\n'}), None),
        ('row-half-is-reached', dict(good_tree(), **{'docs/rows/bad.json': '{}'}),
         'a row needs it non-empty'),
    ]
    failures = 0
    for label, files, expected in cases:
        problem = expect(label, files, expected)
        if problem is None:
            print('PASS %-24s %s' % (label, 'accepted' if expected is None else expected))
        else:
            failures += 1
            print('FAIL %-24s %s' % (label, problem))
    problem = expect_missing_rows_module()
    if problem is None:
        print('PASS %-24s %s' % ('rows-module-missing', 'is missing'))
    else:
        failures += 1
        print('FAIL %-24s %s' % ('rows-module-missing', problem))
    print('-- row half, by its own selftest (tools/check-rows.py) --')
    rows = rows_module()
    row_failures = rows.selftest()
    total = len(cases) + 1
    if failures or row_failures:
        print('FAILED %d of %d document-half checks, row half exit %d' % (failures, total, row_failures))
        return 1
    print('PASS all %d document-half checks, and the row half exit 0' % total)
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description='The repository gate every plan row names.')
    parser.add_argument('--root', default='.', help='the repository root to check (default .)')
    parser.add_argument('--selftest', action='store_true',
                        help='plant one defect per check in a temp root and assert each is caught')
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    root = Path(args.root).resolve()
    try:
        documents, row_count, note = check_all(root)
    except Failure as exc:
        print('check-docs: FAIL ' + str(exc))
        return 1
    print('check-docs: %d markdown file(s) under %s' % (documents, root))
    print('check-docs: %d row(s), %s' % (row_count, note))
    print('check-docs: ok')
    return 0


if __name__ == '__main__':
    sys.exit(main())
