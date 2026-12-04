"""check-docs.py - the docs gate the plan loop requires.

Every row's acceptance names this checker, so it has to exist and each of its checks has to be able to
fail on a real defect. What it checks, and the failure each check is here to stop:

  1. docs/rows/ exists and holds at least one row - a loop with no rows has nothing to drive.
  2. every docs/rows/*.json parses as an object whose "id" equals its filename, with non-empty
     "title", "acceptance" and "note" strings. A row with no acceptance is a row that cannot be
     graded, and a row whose id disagrees with its filename is one the driver cannot claim.
  3. "status" is one of pending/done/blocked - anything else is a status no reader can act on.
  4. "files" is a non-empty list of repo-relative POSIX paths, each inside this root: no drive
     letters, no backslashes, no "..", no absolute paths, and no path under notes/ or logs/ or the
     generated docs/PLAN.json (the driver owns those). A row that declares /tmp/report.md cannot be
     merged page-for-page, and one that declares notes/ collides with the per-turn note files.
  5. every acceptance names a command a shell could run (python, python3, powershell, pwsh, dotnet,
     cargo, npm, git, schtasks, make, uv). "must work" is not an acceptance.
  6. a row whose status is done carries docs/evidence/<id>.md, the path the loop tells workers to
     fill. A done row with no evidence is a claim without a test.
  7. if docs/PLAN.json is present - it is git-ignored, written by the driver's regenerator - its task
     ids must equal the rows' ids exactly, and where an id appears in both its acceptance must match
     the row. A stale index points the loop at work that no longer exists. Its absence is not a
     failure: a fresh clone has none by design. Titles and notes are the regenerator's business and
     are not compared, because a worker may correct its own row's wording.

Usage:
  python tools/check-docs.py --root .
  python tools/check-docs.py --selftest      # plant one defect at a time and assert it is caught
Exit 0 when every check passes; 1 with one line per failure, each naming the file and the reason.
--selftest exists because a gate nobody has seen fail is indistinguishable from a gate that cannot.
"""

import argparse
import json
import sys
from pathlib import Path

STATUSES = ("pending", "done", "blocked")
COMMANDS = ("python ", "python3 ", "powershell", "pwsh ", "dotnet ", "cargo ", "npm ", "git ",
            "schtasks", "make ", "uv ")
RESERVED = ("notes/", "logs/", "docs/PLAN.json")


class Failure(AssertionError):
    """One check, one reason, one file named."""


def load_rows(root):
    rows_dir = root / "docs" / "rows"
    if not rows_dir.is_dir():
        raise Failure("docs/rows/ is missing: the plan loop has no rows to drive")
    paths = sorted(rows_dir.glob("*.json"))
    if not paths:
        raise Failure("docs/rows/ holds no *.json row")
    rows = {}
    for path in paths:
        name = path.name
        try:
            payload = json.loads(path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            raise Failure("docs/rows/%s: not JSON (%s at line %d)" % (name, exc.msg, exc.lineno))
        if not isinstance(payload, dict):
            raise Failure("docs/rows/%s: a row is a JSON object, not %s"
                          % (name, type(payload).__name__))
        for field in ("id", "title", "acceptance", "note"):
            value = payload.get(field)
            if not isinstance(value, str) or not value.strip():
                raise Failure("docs/rows/%s: %r is %r, and a row needs it non-empty"
                              % (name, field, value))
        if payload["id"] != path.stem:
            raise Failure("docs/rows/%s: id %r does not match the filename (the driver claims by id)"
                          % (name, payload["id"]))
        rows[payload["id"]] = (name, payload)
    return rows


def check_status(name, row):
    status = row.get("status")
    if status not in STATUSES:
        raise Failure("docs/rows/%s: status %r is not one of %s"
                      % (name, status, ", ".join(STATUSES)))


def check_files(name, row):
    files = row.get("files")
    if not isinstance(files, list) or not files:
        raise Failure("docs/rows/%s: files is %r, and a row that declares nothing cannot be merged"
                      % (name, files))
    for entry in files:
        if not isinstance(entry, str) or not entry.strip():
            raise Failure("docs/rows/%s: files holds %r, not a path" % (name, entry))
        if "\\" in entry:
            raise Failure("docs/rows/%s: files entry %r uses a backslash; a declared path is POSIX"
                          % (name, entry))
        if entry.startswith("/") or entry[1:3] == ":/":
            raise Failure("docs/rows/%s: files entry %r is absolute; declare it relative to the root"
                          % (name, entry))
        if ".." in entry.split("/"):
            raise Failure("docs/rows/%s: files entry %r leaves the root" % (name, entry))
        if entry.startswith("./"):
            raise Failure("docs/rows/%s: files entry %r carries a leading ./" % (name, entry))
        for reserved in RESERVED:
            if entry == reserved or entry.startswith(reserved):
                raise Failure("docs/rows/%s: files entry %r is driver bookkeeping, not a row's file"
                              % (name, entry))


def check_acceptance(name, row):
    acceptance = row["acceptance"]
    if not any(token in acceptance for token in COMMANDS):
        raise Failure("docs/rows/%s: the acceptance names no command (%s); it must be something a "
                      "shell can run and that can fail"
                      % (name, ", ".join(token.strip() for token in COMMANDS)))


def check_evidence(root, name, row):
    if row.get("status") != "done":
        return
    evidence = root / "docs" / "evidence" / ("%s.md" % row["id"])
    if not evidence.is_file():
        raise Failure("docs/rows/%s: status is done but %s does not exist"
                      % (name, evidence.relative_to(root)))


def check_plan_index(root, rows):
    index = root / "docs" / "PLAN.json"
    if not index.is_file():
        return "docs/PLAN.json absent (git-ignored): index check skipped"
    try:
        payload = json.loads(index.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise Failure("docs/PLAN.json: not JSON (%s at line %d)" % (exc.msg, exc.lineno))
    tasks = payload.get("tasks")
    if not isinstance(tasks, list):
        raise Failure("docs/PLAN.json: no tasks list")
    indexed = {}
    for task in tasks:
        if not isinstance(task, dict) or not isinstance(task.get("id"), str):
            raise Failure("docs/PLAN.json: a task has no string id: %r" % (task,))
        indexed[task["id"]] = task
    only_index = sorted(set(indexed) - set(rows))
    only_rows = sorted(set(rows) - set(indexed))
    if only_index or only_rows:
        raise Failure("docs/PLAN.json is stale: indexed but not a row %r, a row but not indexed %r"
                      % (only_index, only_rows))
    for task_id, task in indexed.items():
        name, row = rows[task_id]
        if task.get("acceptance") != row["acceptance"]:
            raise Failure("docs/PLAN.json: %r carries a different acceptance than docs/rows/%s"
                          % (task_id, name))
    return "docs/PLAN.json agrees with %d row(s)" % len(indexed)


CHECKS = (check_status, check_files, check_acceptance)

GOOD_ROW = {
    "id": "a-good-row",
    "title": "A row whose acceptance can run",
    "acceptance": "python tools/check-docs.py --root . must exit 0",
    "note": "the selftest's own baseline row",
    "files": ["tools/check-docs.py"],
    "kind": "none",
    "size": "small",
    "budget": 5,
    "origin": "worker",
    "status": "pending",
    "position": 1,
}


def _plant(root, rows, plan=None, skip_rows_dir=False):
    docs = root / "docs"
    if not skip_rows_dir:
        (docs / "rows").mkdir(parents=True, exist_ok=True)
        for name, payload in rows.items():
            text = payload if isinstance(payload, str) else json.dumps(payload, indent=1)
            (docs / "rows" / ("%s.json" % name)).write_text(text, encoding="utf-8")
    if plan is not None:
        docs.mkdir(parents=True, exist_ok=True)
        (docs / "PLAN.json").write_text(json.dumps(plan, indent=1), encoding="utf-8")


def _variant(**changes):
    row = dict(GOOD_ROW)
    row.update(changes)
    return row


SELFTEST_CASES = [
    # one planted defect per case; the expectation is the substring the failure must carry
    ("good-tree-passes", {"a-good-row": GOOD_ROW}, None, None),
    ("no-rows-dir", {}, None, "docs/rows/ is missing"),
    ("not-json", {"a-good-row": "{not json"}, None, "not JSON"),
    ("id-mismatch", {"a-good-row": _variant(id="another-id")}, None, "does not match the filename"),
    ("empty-acceptance", {"a-good-row": _variant(acceptance="")}, None, "'acceptance' is ''"),
    ("bad-status", {"a-good-row": _variant(status="finished")}, None, "status 'finished'"),
    ("no-files", {"a-good-row": _variant(files=[])}, None, "declares nothing"),
    ("absolute-path", {"a-good-row": _variant(files=["C:/tmp/x.md"])}, None, "is absolute"),
    ("backslash-path", {"a-good-row": _variant(files=["tools\\check-docs.py"])}, None,
     "uses a backslash"),
    ("leaves-root", {"a-good-row": _variant(files=["../outside.md"])}, None, "leaves the root"),
    ("reserved-path", {"a-good-row": _variant(files=["notes/2026-12-04-turn.txt"])}, None,
     "driver bookkeeping"),
    ("acceptance-no-command", {"a-good-row": _variant(acceptance="it must work")}, None,
     "names no command"),
    ("done-without-evidence", {"a-good-row": _variant(status="done")}, None,
     "does not exist"),
    ("stale-plan-index", {"a-good-row": GOOD_ROW},
     {"tasks": [dict(GOOD_ROW, id="a-row-that-does-not-exist")]}, "is stale"),
    ("plan-acceptance-drift", {"a-good-row": GOOD_ROW},
     {"tasks": [dict(GOOD_ROW, acceptance="python other.py must exit 0")]},
     "carries a different acceptance"),
]


def selftest():
    import tempfile
    failures = 0
    for label, rows, plan, expected in SELFTEST_CASES:
        with tempfile.TemporaryDirectory(prefix="check-docs-selftest-") as folder:
            root = Path(folder)
            _plant(root, rows or {}, plan=plan, skip_rows_dir=(rows == {}))
            try:
                run(root)
            except Failure as exc:
                if expected is None:
                    failures += 1
                    print("FAIL %-24s a good tree was rejected: %s" % (label, exc))
                elif expected not in str(exc):
                    failures += 1
                    print("FAIL %-24s expected %r in %r" % (label, expected, str(exc)))
                else:
                    print("PASS %-24s %s" % (label, exc))
            else:
                if expected is None:
                    print("PASS %-24s accepted" % label)
                else:
                    failures += 1
                    print("FAIL %-24s the defect %r was accepted" % (label, expected))
    if failures:
        print("FAILED %d of %d checks" % (failures, len(SELFTEST_CASES)))
        return 1
    print("PASS all %d checks" % len(SELFTEST_CASES))
    return 0


def run(root):
    rows = load_rows(root)
    for _row_id, (name, row) in sorted(rows.items()):
        for check in CHECKS:
            check(name, row)
        check_evidence(root, name, row)
    note = check_plan_index(root, rows)
    return rows, note


def main(argv=None):
    parser = argparse.ArgumentParser(description="The docs gate for the plan loop.")
    parser.add_argument("--root", default=".", help="the repository root to check (default .)")
    parser.add_argument("--quiet", action="store_true", help="print only failures and the summary")
    parser.add_argument("--selftest", action="store_true",
                        help="plant one defect at a time in a temp root and assert it is caught")
    args = parser.parse_args(argv)
    if args.selftest:
        return selftest()
    root = Path(args.root).resolve()
    try:
        rows, note = run(root)
    except Failure as exc:
        print("FAILED %s" % exc)
        print("FAILED 1 check")
        return 1
    if not args.quiet:
        for row_id, (name, row) in sorted(rows.items()):
            print("ok %-46s %-8s files=%d  %s"
                  % (row_id, row["status"], len(row["files"]), name))
        print("note: %s" % note)
    print("OK %d row(s) in %s" % (len(rows), root))
    return 0


if __name__ == "__main__":
    sys.exit(main())
