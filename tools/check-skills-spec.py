#!/usr/bin/env python3
"""Gate: a skill a session is told it has must also satisfy the Agent Skills spec.

Why this file exists in THIS repository (2026-12-04). The spec check lived only in
C:/Users/kevin/harness-lab/tools/check-skills-spec.py, so no plan row here could run it, and a session
could be handed a skill whose frontmatter is out of spec - which is how a skill the session believes it has
fails to load. The two violations it found were real and both were in the vendored pack:

  * ~/.omp/vendor/anthropic-skills/skills/claude-api/SKILL.md - description 1,068 characters against the
    spec's 1,024 limit;
  * ~/.omp/vendor/anthropic-skills/template/SKILL.md - name 'template-skill' in a directory called
    'template'.

Upstream anthropics/skills still has both (checked against origin/main c82f95b, 8 commits past the pinned
683bc88), so a pin cannot fix them: the substrate itself was patched in the vendored copy and committed
there (anthropic-skills 867f478) rather than left as a dirty tree. This gate reads that same substrate, so
it goes red again if a re-pull brings the violations back or if a NEW skill breaks a rule.

Rules checked (agentskills.io spec, read 2026-11-06):
  * name: 1..64 chars, lowercase letters/digits/hyphens, no leading, trailing or doubled hyphen
  * name == the parent directory's name
  * description: 1..1024 characters, counted after YAML folding
  * compatibility: <= 500 characters when present
  * body: under 500 lines - the spec's recommendation, so a warning and never a failure

Exit 0 when every discovered SKILL.md conforms, 1 otherwise (each violation named). A root that does not
exist is a FAILURE, not a skip: learned 2026-11-08, when both roots were absent, the check printed
"checked 0 ... errors=0" and exited 0, so a vendored tree that had been moved read as clean.

Usage:
  python tools/check-skills-spec.py                  # ~/.omp/vendor and ~/.omp/skills
  python tools/check-skills-spec.py --root DIR       # repeatable; an explicit set instead
  python tools/check-skills-spec.py --json
  python tools/check-skills-spec.py --selftest       # prove the gate can fail, on fixtures it builds
"""
import argparse
import json
import os
import pathlib
import re
import subprocess
import sys
import tempfile

NAME_RE = re.compile(r'^[a-z0-9]+(-[a-z0-9]+)*$')
DEFAULT_ROOTS = ('~/.omp/vendor', '~/.omp/skills')
BLOCK_SCALARS = ('|', '|-', '|+', '>', '>-', '>+')
NAME_MAX, DESC_MAX, COMPAT_MAX, BODY_RECOMMENDED = 64, 1024, 500, 500


def front_matter(text):
    """Parse the YAML frontmatter far enough to measure the fields the spec limits.

    Block scalars are the trap this gate exists for: `description: |-` followed by indented continuation
    lines is the shape every long description takes, and a naive per-line split reads the value as `|-`
    (two characters) and passing the 1,024 limit - which is exactly how the claude-api violation survived
    in the harness-lab copy until it was measured properly. Continuation lines are folded the way YAML
    folds them: newlines kept for `|`, replaced by spaces for `>`.
    """
    if not text.startswith('---'):
        return {}
    end = text.find('\n---', 3)
    if end < 0:
        return {}
    lines = text[3:end].splitlines()
    out, i = {}, 0
    while i < len(lines):
        line = lines[i]
        i += 1
        if not line.strip() or line.lstrip().startswith('#') or ':' not in line:
            continue
        key, val = (part.strip() for part in line.split(':', 1))
        if val in BLOCK_SCALARS:
            block, indent = [], None
            while i < len(lines):
                nxt = lines[i]
                if nxt.strip():
                    pad = len(nxt) - len(nxt.lstrip())
                    if pad == 0:
                        break
                    if indent is None:
                        indent = pad
                    if pad < indent:
                        break
                    block.append(nxt[indent:])
                else:
                    block.append('')
                i += 1
            while block and block[-1] == '':
                block.pop()
            out[key] = ('\n' if val.startswith('|') else ' ').join(block)
        else:
            out[key] = val.strip('"').strip("'")
    return out


def check_file(skill, root, errors, warnings):
    text = skill.read_text(encoding='utf-8', errors='replace')
    fm = front_matter(text)
    name, desc = fm.get('name', ''), fm.get('description', '')
    parent = skill.parent.name
    rel = str(skill.relative_to(root))
    if not name:
        errors.append(f'{rel}: no name')
    else:
        if len(name) > NAME_MAX:
            errors.append(f'{rel}: name {len(name)} > {NAME_MAX}')
        if not NAME_RE.match(name):
            errors.append(f'{rel}: name {name!r} is not lowercase/digit/hyphen')
        if name != parent:
            errors.append(f'{rel}: name {name!r} != directory {parent!r}')
    if not desc:
        errors.append(f'{rel}: no description')
    elif len(desc) > DESC_MAX:
        errors.append(f'{rel}: description {len(desc)} > {DESC_MAX}')
    compat = fm.get('compatibility', '')
    if compat and len(compat) > COMPAT_MAX:
        errors.append(f'{rel}: compatibility {len(compat)} > {COMPAT_MAX}')
    lines = len(text.splitlines())
    if lines > BODY_RECOMMENDED:
        warnings.append(f'{rel}: body {lines} lines (spec recommends under {BODY_RECOMMENDED})')


def run(roots):
    """Return (seen, errors, warnings) for the given roots."""
    errors, warnings, seen = [], [], 0
    for root in roots:
        if not root.is_dir():
            errors.append(f'{root}: no such directory - nothing was checked there')
            continue
        for skill in sorted(root.rglob('SKILL.md')):
            seen += 1
            check_file(skill, root, errors, warnings)
    if seen == 0:
        errors.append('no SKILL.md files found under any root - nothing was checked')
    return seen, errors, warnings


def main(argv=None):
    ap = argparse.ArgumentParser(description='Check skills against the Agent Skills spec.')
    ap.add_argument('--root', action='append', default=None,
                    help='root to scan; repeatable. Defaults to ~/.omp/vendor and ~/.omp/skills')
    ap.add_argument('--json', action='store_true', help='machine-readable output')
    ap.add_argument('--selftest', action='store_true',
                    help='build fixture trees and prove the gate fails on each violation and passes a clean tree')
    args = ap.parse_args(argv)
    if args.selftest:
        return selftest()
    roots = [pathlib.Path(p) for p in args.root] if args.root else [pathlib.Path(os.path.expanduser(p)) for p in DEFAULT_ROOTS]
    seen, errors, warnings = run(roots)
    if args.json:
        json.dump({'checked': seen, 'roots': [str(r) for r in roots],
                   'errors': errors, 'warnings': warnings}, sys.stdout, indent=2)
        sys.stdout.write('\n')
    else:
        print(f'checked {seen} SKILL.md files in {", ".join(str(r) for r in roots)}')
        print(f'errors={len(errors)} warnings={len(warnings)}')
        for line in errors + warnings:
            print('  ' + line)
    return 0 if not errors else 1


# ---------------------------------------------------------------------------------------------------
# --selftest: a gate that has never been seen to fail is not a gate. Each fixture tree holds one defect,
# so a fixture that passes by accident is caught by name rather than by a total count.
# ---------------------------------------------------------------------------------------------------

def _write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding='utf-8')


def _skill(rel_dir, frontmatter, body='Body.\n'):
    return f'---\n{frontmatter}\n---\n\n{body}'


def selftest():
    long_desc = 'x' * 1025          # one character over the limit, as a block scalar
    ok_desc = 'y' * 1017            # the shape the patched claude-api description has
    cases = []

    with tempfile.TemporaryDirectory(prefix='skills-spec-selftest-') as tmp:
        tmp = pathlib.Path(tmp)

        clean = tmp / 'clean'
        _write(clean / 'skills' / 'alpha' / 'SKILL.md', _skill('alpha', 'name: alpha\ndescription: Short and in spec.'))
        _write(clean / 'skills' / 'beta' / 'SKILL.md', _skill('beta', f'name: beta\ndescription: |-\n  {ok_desc}\ncompatibility: done'))
        cases.append(('clean tree passes', ['--root', str(clean)], 0, []))

        bad_name = tmp / 'bad-name'
        _write(bad_name / 'gamma' / 'SKILL.md', _skill('gamma', 'name: gamma-skill\ndescription: Name differs from its directory.'))
        cases.append(('name != directory is named', ['--root', str(bad_name)], 1, ['name \'gamma-skill\' != directory \'gamma\'']))

        bad_regex = tmp / 'bad-regex'
        _write(bad_regex / 'Delta' / 'SKILL.md', _skill('Delta', 'name: Delta\ndescription: Uppercase name.'))
        cases.append(('uppercase name is named', ['--root', str(bad_regex)], 1, ['is not lowercase/digit/hyphen']))

        long_block = tmp / 'long-block'
        _write(long_block / 'skills' / 'gamma' / 'SKILL.md',
               _skill('gamma', f'name: gamma\ndescription: |-\n  {long_desc}'))
        cases.append(('block-scalar description over 1024 is named', ['--root', str(long_block)], 1,
                      ['description 1025 > 1024']))

        no_desc = tmp / 'no-desc'
        _write(no_desc / 'delta' / 'SKILL.md', _skill('delta', 'name: delta'))
        cases.append(('missing description is named', ['--root', str(no_desc)], 1, ['no description']))

        long_compat = tmp / 'long-compat'
        _write(long_compat / 'epsilon' / 'SKILL.md',
               _skill('epsilon', f'name: epsilon\ndescription: Fine.\ncompatibility: {"z" * 501}'))
        cases.append(('compatibility over 500 is named', ['--root', str(long_compat)], 1,
                      ['compatibility 501 > 500']))

        long_body = tmp / 'long-body'
        _write(long_body / 'zeta' / 'SKILL.md',
               _skill('zeta', 'name: zeta\ndescription: Fine.', 'line\n' * 520))
        cases.append(('long body warns and still passes', ['--root', str(long_body)], 0,
                      ['body 525 lines (spec recommends under 500)']))

        empty = tmp / 'empty'
        (empty / 'skills').mkdir(parents=True)
        cases.append(('a tree with no SKILL.md fails', ['--root', str(empty)], 1,
                      ['no SKILL.md files found']))

        cases.append(('a missing root fails', ['--root', str(tmp / 'absent')], 1,
                      ['no such directory']))

        failures = []
        for label, argv, want_code, want_text in cases:
            proc = subprocess.run([sys.executable, __file__] + argv, capture_output=True, text=True)
            out = proc.stdout + proc.stderr
            if proc.returncode != want_code:
                failures.append(f'{label}: exit {proc.returncode}, wanted {want_code}')
                continue
            for needle in want_text:
                if needle not in out:
                    failures.append(f'{label}: output does not contain {needle!r}')
        print(f'selftest: {len(cases)} cases, {len(cases) - len(failures)} passed')
        for f in failures:
            print('  FAIL ' + f)
        return 0 if not failures else 1


if __name__ == '__main__':
    sys.exit(main())
