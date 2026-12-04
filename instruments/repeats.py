"""repeats.py - the repeat protocol: N runs at -t 1, a paired comparison, the settings per request.

Why this is a script and not a paragraph (2026-12-04). Two measured facts made one run per arm
indefensible, and both were already in this repo's notes as prose:

  * at temperature 0 with a pinned seed, f16 produced two different 25-fact lists against itself on
    16 CPU threads (KV-Q8-VS-F16-2026-12-04.md). The thread count is an input to the answer, so a
    repeat holds it at 1 or it measures the scheduler rather than the arm.
  * the knowledge A/B of 2026-10-09 compared two stacks with a paired McNemar and quoted a
    1.33-point standard error. Both were sentences in AGENTS.md; neither could be re-run.

Every number this prints is one of four things:

  settings   one dict per request - arm, model, engine build, quant, kv type, ctx, threads,
             temperature, seed, max_tokens, endpoint - carried inside every record, so a later reader
             can say which build produced an answer without trusting a session note. A settings block
             that omits a required field, or that says threads != 1, is refused by name.
  self flip  the same arm over N runs must give the same verdict on the same item. A flip is counted
             and announced, and it makes the comparison VOID rather than being averaged away.
  paired     b = arm A right and B wrong, c = the other way round. Exact McNemar on the discordant
             pairs, the paired standard error of the difference, and the unpaired standard error the
             1.33-point figure came from, printed beside it.
  verdict    three outcomes only: RESOLVED, NOT RESOLVED at this n, or VOID. A p above alpha is never
             reported as "the same" - a null is not an equality, and a saturated item set is named a
             ceiling, not a win.

Nothing here starts a model. `--run` drives an OpenAI-compatible endpoint (llama-server's
/v1/chat/completions) and appends one JSON line per request as it goes, so a killed run keeps its
finished items; `--selftest` drives stubs whose flip rate is known by construction, so the statistics
are asserted exactly and the test needs no model.

Usage:
  python instruments/repeats.py --selftest
  python instruments/repeats.py --run --arm q8 --prompts p.jsonl --runs 3 --out q8.jsonl \
      --endpoint http://127.0.0.1:8080 --model qwen3.8 --engine-build b12611 \
      --quant q2_0 --kv int8 --ctx 32768
  python instruments/repeats.py --compare q8.jsonl f16.jsonl --variable kv
"""

import argparse
import contextlib
import hashlib
import io
import json
import math
import sys
import time
import urllib.request
from dataclasses import dataclass
from pathlib import Path

PROMPT_KEYS = ("id", "prompt", "expected")
REQUIRED_FIELDS = ("model", "engine_build", "quant", "kv")


class Refused(Exception):
    """A request the protocol will not run, naming the field and the reason."""


class CompareRefused(Refused):
    """Two arms that cannot be compared as paired evidence."""


def norm(text):
    """Whitespace-collapsed, case-folded comparison - the lab scores exact answers, not prose."""
    return " ".join(str(text).split()).strip().casefold()


def sha256_text(text):
    return hashlib.sha256(str(text).encode("utf-8")).hexdigest()


# --------------------------------------------------------------------------------------------
# statistics: three functions, each asserted against hand arithmetic in --selftest
# --------------------------------------------------------------------------------------------

def mcnemar_exact(b, c):
    """Two-sided exact McNemar p on b and c discordant pairs (b + c > 0).

    The null is that a discordant pair is a fair coin, so p = min(1, 2 * P(X <= min(b, c))).
    Exact rather than chi-square because the lab's comparisons are n in the tens, where the
    asymptotic test is optimistic.
    """
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(k + 1)) / (2 ** n)
    return min(1.0, 2.0 * tail)


def paired_se(b, c, n):
    """Standard error of the difference in proportions from paired binary outcomes.

    Var(p1 - p2) = (b + c - (b - c)^2 / n) / n^2 with b, c the two discordant counts over n pairs.
    The (b - c)^2 term is what an unpaired formula cannot see, so it is computed, not approximated.
    """
    if n <= 0:
        raise ValueError("paired_se needs a positive pair count")
    var = (b + c - (b - c) ** 2 / n) / (n * n)
    return math.sqrt(max(var, 0.0))


def unpaired_se(p1, p2, n1, n2):
    """The textbook independent-samples SE - the formula behind the lab's 1.33-point figure."""
    return math.sqrt(p1 * (1.0 - p1) / n1 + p2 * (1.0 - p2) / n2)


# --------------------------------------------------------------------------------------------
# settings: the per-request block, and the refusals that keep it honest
# --------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Settings:
    arm: str = "base"
    model: str = ""
    engine_build: str = ""
    quant: str = ""
    kv: str = ""
    ctx: int = 32768
    threads: int = 1
    temperature: float = 0.0
    seed: int = 1234
    max_tokens: int = 2048
    endpoint: str = ""

    def validate(self):
        if self.threads != 1:
            raise Refused(
                "threads must be 1, not %d: at 16 CPU threads f16 produced two different 25-fact "
                "lists against itself (KV-Q8-VS-F16-2026-12-04.md), so a repeat at that width "
                "measures the scheduler, not the arm. Start the server with -t 1." % self.threads)
        if self.temperature != 0:
            raise Refused(
                "temperature must be 0, not %r: the self-flip check only means something on a "
                "deterministic arm. A sampling arm needs a different instrument." % (self.temperature,))
        missing = [name for name in REQUIRED_FIELDS if not str(getattr(self, name)).strip()]
        if missing:
            raise Refused(
                "settings block does not name %s: a record that does not name its build, quant and "
                "kv type cannot be read back later, which is the whole point of writing it per "
                "request." % ", ".join(missing))
        if int(self.ctx) <= 0:
            raise Refused("ctx must be positive, not %r" % (self.ctx,))
        if int(self.max_tokens) <= 0:
            raise Refused("max_tokens must be positive, not %r" % (self.max_tokens,))

    def as_dict(self):
        return {
            "arm": self.arm,
            "model": self.model,
            "engine_build": self.engine_build,
            "quant": self.quant,
            "kv": self.kv,
            "ctx": int(self.ctx),
            "threads": int(self.threads),
            "temperature": float(self.temperature),
            "seed": int(self.seed),
            "max_tokens": int(self.max_tokens),
            "endpoint": self.endpoint,
        }

    def sha256(self):
        return sha256_text(json.dumps(self.as_dict(), sort_keys=True))

    def seed_for(self, run):
        """The seed actually sent, recorded beside the answer - a request with no seed is seeded by
        a constant on at least one engine (Strata #7497), so it is always named here."""
        return int(self.seed) + int(run)


# --------------------------------------------------------------------------------------------
# responders: one HTTP, two stubs whose flip rate is known by construction
# --------------------------------------------------------------------------------------------

class HttpResponder:
    """llama-server's /v1/chat/completions, no third-party dependency."""

    def __init__(self, timeout=600.0):
        self.timeout = float(timeout)

    def complete(self, prompt, settings, run):
        body = {
            "model": settings.model,
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0,
            "seed": settings.seed_for(run),
            "max_tokens": int(settings.max_tokens),
            "stream": False,
        }
        request = urllib.request.Request(
            settings.endpoint.rstrip("/") + "/v1/chat/completions",
            data=json.dumps(body).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(request, timeout=self.timeout) as handle:
            payload = json.loads(handle.read().decode("utf-8", "replace"))
        message = (payload.get("choices") or [{}])[0].get("message") or {}
        answer = message.get("content") or ""
        reasoning = message.get("reasoning_content") or ""
        usage = payload.get("usage") or {}
        return answer, str(payload.get("model") or ""), reasoning, usage


class StubResponder:
    """A responder whose error rate is known, so --selftest can assert the arithmetic.

    wrong_ids      the items this arm gets wrong on every run (the deterministic mistake)
    run_flip       the chance that any single run also gets a wrong item right, or a right item
                   wrong - drawn per (seed, run, item) from a hash, so it does not depend on call
                   order and a failure is reproducible
    expected_error_rate
                   len(wrong)/n + (1 - len(wrong)/n) * run_flip, exactly. With run_flip == 0 the
                   realised rate equals it to the item.
    """

    def __init__(self, answers, wrong_ids=(), run_flip=0.0, seed=7):
        # answers: prompt text -> (item id, correct answer)
        self.answers = dict(answers)
        self.wrong_ids = set(wrong_ids)
        self.run_flip = float(run_flip)
        self.seed = int(seed)
        self.calls = []
        self.seen_threads = set()

    @property
    def expected_error_rate(self):
        n = len(self.answers)
        deterministic = len(self.wrong_ids) / n
        return deterministic + (1.0 - deterministic) * self.run_flip

    def _flips(self, item_id, run):
        if self.run_flip <= 0.0:
            return False
        digest = hashlib.sha256(("%d|%d|%s" % (self.seed, run, item_id)).encode("utf-8")).digest()
        return int.from_bytes(digest[:4], "big") / 2.0 ** 32 < self.run_flip

    def complete(self, prompt, settings, run):
        if prompt not in self.answers:
            raise Refused("stub has no answer for prompt %r" % (prompt,))
        item_id, correct = self.answers[prompt]
        self.calls.append((item_id, run))
        self.seen_threads.add(int(settings.threads))
        wrong = (item_id in self.wrong_ids) != self._flips(item_id, run)
        return (("WRONG-" + str(correct)) if wrong else correct), settings.model, "", {}


class RecordingStub(StubResponder):
    """A stub that also keeps the settings it was handed, for the per-request assertion."""

    def __init__(self, *args, **kwargs):
        StubResponder.__init__(self, *args, **kwargs)
        self.seen_settings = []

    def complete(self, prompt, settings, run):
        self.seen_settings.append(settings.as_dict())
        return StubResponder.complete(self, prompt, settings, run)


# --------------------------------------------------------------------------------------------
# running one arm
# --------------------------------------------------------------------------------------------

def load_prompts(path):
    """JSONL (or a JSON list) of {"id", "prompt", "expected"} - the item set the arms are paired on."""
    path = Path(path)
    if not path.exists():
        raise Refused("no prompts at %s" % path)
    raw = path.read_text(encoding="utf-8").splitlines()
    items = []
    if len(raw) == 1 and raw[0].strip().startswith("["):
        loaded = json.loads(raw[0])
        rows = [(1, row) for row in loaded]
    else:
        rows = []
        for number, line in enumerate(raw, 1):
            if not line.strip():
                continue
            try:
                rows.append((number, json.loads(line)))
            except json.JSONDecodeError as exc:
                raise Refused("%s:%d: not JSON (%s)" % (path, number, exc.msg))
    for number, row in rows:
        if not isinstance(row, dict):
            raise Refused("%s:%d: a prompt is an object, not %s" % (path, number, type(row).__name__))
        missing = [key for key in PROMPT_KEYS if key not in row]
        if missing:
            raise Refused("%s:%d: prompt is missing %s" % (path, number, ", ".join(missing)))
        items.append({"id": str(row["id"]), "prompt": row["prompt"], "expected": row["expected"]})
    if not items:
        raise Refused("no prompts at %s: an empty item set is not an arm" % path)
    seen = set()
    for item in items:
        if item["id"] in seen:
            raise Refused("prompt id %r appears twice: a paired comparison keys on the id"
                          % item["id"])
        seen.add(item["id"])
    return items


def _finished(out_path, arm):
    """(item, run) pairs already in the evidence file, so --resume continues instead of repeating."""
    done = set()
    path = Path(out_path)
    if not path.exists():
        return done
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise Refused("%s:%d: the evidence file is not JSONL (%s)" % (path, number, exc.msg))
        if record.get("arm") != arm:
            raise Refused(
                "%s already holds arm %r, not %r: one file is one arm, because a paired comparison "
                "reads the arm from its settings block." % (path, record.get("arm"), arm))
        done.add((str(record.get("item")), int(record.get("run"))))
    return done


def run_arm(settings, prompts, runs, responder, out_path, resume=False):
    """N runs of one arm over one item set. Every request appends one JSON line, flushed."""
    settings.validate()
    if runs < 1:
        raise Refused("runs must be at least 1, not %d" % runs)
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = _finished(out_path, settings.arm) if resume else set()
    if not resume and out_path.exists():
        out_path.write_text("", encoding="utf-8")

    block = settings.as_dict()
    block_sha = settings.sha256()
    records = []
    mismatches = set()
    empty_answers = 0
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    with out_path.open("a", encoding="utf-8", newline="\n") as handle:
        for run in range(runs):
            for item in prompts:
                if (item["id"], run) in done:
                    continue
                clock = time.perf_counter()
                answer, served, reasoning, usage = responder.complete(item["prompt"], settings, run)
                elapsed = round((time.perf_counter() - clock) * 1000.0, 1)
                correct = norm(answer) == norm(item["expected"])
                if not str(answer).strip():
                    empty_answers += 1
                if served and served != settings.model:
                    mismatches.add(served)
                record = {
                    "arm": settings.arm,
                    "item": item["id"],
                    "run": run,
                    "correct": bool(correct),
                    "answer": answer,
                    "answer_chars": len(answer),
                    "reasoning_chars": len(reasoning),
                    "answer_sha256": sha256_text(answer),
                    "served_model": served,
                    "model_mismatch": bool(served and served != settings.model),
                    "prompt_sha256": sha256_text(item["prompt"]),
                    "expected": item["expected"],
                    "latency_ms": elapsed,
                    "usage": usage,
                    "seed_sent": settings.seed_for(run),
                    "settings": block,
                    "settings_sha256": block_sha,
                    "started_utc": started,
                }
                handle.write(json.dumps(record, sort_keys=True) + "\n")
                handle.flush()
                records.append(record)

    if empty_answers:
        print("ANNOUNCED: %d of %d requests returned an empty answer field; those count as wrong. "
              "An engine that answers inside reasoning_content and leaves content empty is the "
              "truncation class, not a scoring choice (2026-10-08 census)."
              % (empty_answers, len(records) or 1))
    if mismatches:
        raise Refused(
            "the endpoint served %s where the arm declares %r: a fallback must announce itself, and "
            "a rate taken from a different model is not this arm's rate."
            % (", ".join(sorted(mismatches)), settings.model))
    print("ran arm %r: %d records, %d runs, %d items, settings sha256 %s"
          % (settings.arm, len(records), runs, len(prompts), block_sha[:12]))
    return records


# --------------------------------------------------------------------------------------------
# comparing two arms
# --------------------------------------------------------------------------------------------

@dataclass
class ArmFile:
    settings: dict
    records: list
    outcomes: dict      # item -> set of bools across runs
    runs: set
    prompt_sha: dict    # item -> prompt sha256


def load_arm(path):
    path = Path(path)
    if not path.exists():
        raise CompareRefused("no evidence at %s" % path)
    records = []
    block = None
    block_sha = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            record = json.loads(line)
        except json.JSONDecodeError as exc:
            raise CompareRefused("%s:%d: not JSON (%s)" % (path, number, exc.msg))
        for key in ("arm", "item", "run", "correct", "settings", "settings_sha256"):
            if key not in record:
                raise CompareRefused("%s:%d: record has no %r" % (path, number, key))
        if block is None:
            block, block_sha = record["settings"], record["settings_sha256"]
        elif record["settings"] != block:
            differing = sorted(k for k in record["settings"] if record["settings"].get(k) != block.get(k))
            raise CompareRefused(
                "%s:%d: the settings changed mid-run (%s): that file is two arms wearing one label"
                % (path, number, ", ".join(differing) or "unknown key"))
        records.append(record)
    if not records:
        raise CompareRefused("no records at %s" % path)
    if sha256_text(json.dumps(block, sort_keys=True)) != block_sha:
        raise CompareRefused("%s: settings_sha256 does not match the settings block it names" % path)
    outcomes, runs, prompt_sha = {}, set(), {}
    for record in records:
        item = str(record["item"])
        outcomes.setdefault(item, set()).add(bool(record["correct"]))
        runs.add(int(record["run"]))
        prompt_sha.setdefault(item, record.get("prompt_sha256"))
    return ArmFile(block, records, outcomes, runs, prompt_sha)


def self_flips(arm):
    """Items whose verdict was not the same on every run - the arm did not repeat itself."""
    return sorted(item for item, seen in arm.outcomes.items() if len(seen) > 1)


def percent(values):
    return sum(1 for value in values if value) / len(values) if values else 0.0


def compare(path_a, path_b, variable="kv", alpha=0.05):
    a, b = load_arm(path_a), load_arm(path_b)
    if a.settings.get("arm") == b.settings.get("arm"):
        raise CompareRefused("both files carry arm %r: label the arms differently (--arm)"
                             % a.settings.get("arm"))
    if variable not in a.settings:
        raise CompareRefused(
            "%r is not a recorded setting; recorded settings are %s"
            % (variable, ", ".join(sorted(a.settings))))
    differing = [k for k in sorted(set(a.settings) | set(b.settings))
                 if k not in ("arm", variable) and a.settings.get(k) != b.settings.get(k)]
    if differing:
        raise CompareRefused(
            "settings differ in %s; only %r may differ between arms, or the comparison attributes "
            "two changes to one"
            % (", ".join("%s=%r vs %r" % (k, a.settings.get(k), b.settings.get(k)) for k in differing),
               variable))
    if a.settings[variable] == b.settings[variable]:
        raise CompareRefused("%r is %r in both arms: there is no variable to compare"
                             % (variable, a.settings[variable]))

    shared = sorted(set(a.outcomes) & set(b.outcomes))
    if not shared:
        raise CompareRefused("the two arms answered no item in common: %s vs %s"
                             % (len(a.outcomes), len(b.outcomes)))
    missing_a = sorted(set(b.outcomes) - set(a.outcomes))
    missing_b = sorted(set(a.outcomes) - set(b.outcomes))
    if missing_a or missing_b:
        detail = []
        if missing_b:
            detail.append("%s has no record for %s" % (b.settings["arm"], ", ".join(missing_b[:5])))
        if missing_a:
            detail.append("%s has no record for %s" % (a.settings["arm"], ", ".join(missing_a[:5])))
        raise CompareRefused("item sets differ, so the pairs are not pairs: " + "; ".join(detail))
    drifted = [item for item in shared if a.prompt_sha.get(item) != b.prompt_sha.get(item)]
    if drifted:
        raise CompareRefused(
            "the same item id was given different prompt bytes in the two arms (%s): the pair would "
            "compare two questions" % ", ".join(drifted[:5]))

    if a.runs != b.runs:
        raise CompareRefused(
            "run sets differ (%s vs %s): the self-flip check has to be symmetric, so both arms run "
            "the same N" % (sorted(a.runs), sorted(b.runs)))

    flips_a, flips_b = self_flips(a), self_flips(b)
    report = {
        "arm_a": a.settings["arm"],
        "arm_b": b.settings["arm"],
        "variable": variable,
        "value_a": a.settings[variable],
        "value_b": b.settings[variable],
        "items": len(shared),
        "runs": len(a.runs),
        "records_a": len(a.records),
        "records_b": len(b.records),
        "accuracy_a": percent([r["correct"] for r in a.records]),
        "accuracy_b": percent([r["correct"] for r in b.records]),
        "self_flips_a": flips_a,
        "self_flips_b": flips_b,
        "b": None,
        "c": None,
        "difference": None,
        "paired_se": None,
        "unpaired_se": None,
        "p": None,
        "verdict": "",
    }
    if flips_a or flips_b:
        report["verdict"] = (
            "VOID: %s and %s, over %d runs. The arms did not repeat themselves, so a difference "
            "between them cannot be told from the engine's own variance - run again at -t 1 and "
            "check the engine build, then compare; do not average these runs."
            % ("%s flipped on %d of %d items" % (a.settings["arm"], len(flips_a), len(shared)),
               "%s flipped on %d of %d items" % (b.settings["arm"], len(flips_b), len(shared)),
               len(a.runs)))
        report["flip_items_a"] = flips_a[:20]
        report["flip_items_b"] = flips_b[:20]
        return report

    outcomes_a = {item: next(iter(a.outcomes[item])) for item in shared}
    outcomes_b = {item: next(iter(b.outcomes[item])) for item in shared}
    only_a = sum(1 for item in shared if outcomes_a[item] and not outcomes_b[item])
    only_b = sum(1 for item in shared if outcomes_b[item] and not outcomes_a[item])
    n = len(shared)
    p_a = sum(1 for item in shared if outcomes_a[item]) / n
    p_b = sum(1 for item in shared if outcomes_b[item]) / n
    difference = (only_a - only_b) / n
    report.update({
        "b": only_a,
        "c": only_b,
        "difference": difference,
        "paired_se": paired_se(only_a, only_b, n),
        "unpaired_se": unpaired_se(p_a, p_b, n, n),
        "p": mcnemar_exact(only_a, only_b),
    })
    if only_a + only_b == 0:
        report["verdict"] = (
            "NOT RESOLVED at n=%d items x %d runs: 0 discordant pairs. %s"
            % (n, len(a.runs),
               "Both arms are perfect on this set, so the item set is saturated and it can no longer "
               "separate them - the instrument needs harder items, not more runs."
               if p_a == 1.0 and p_b == 1.0 else
               "The arms disagree on nothing here; that is a ceiling of this item set, not equality."))
    elif report["p"] < alpha:
        ahead = a.settings["arm"] if difference > 0 else b.settings["arm"]
        report["verdict"] = (
            "RESOLVED at alpha=%g: %s ahead by %.3f - %d item(s) %s only against %d the other way, "
            "exact McNemar p=%.3g over %d items x %d runs. A difference smaller than this needs more "
            "items, not more repeats of these."
            % (alpha, ahead, abs(difference), max(only_a, only_b),
               a.settings["arm"] if difference > 0 else b.settings["arm"], min(only_a, only_b),
               report["p"], n, len(a.runs)))
    else:
        report["verdict"] = (
            "NOT RESOLVED at n=%d items x %d runs: the difference is %+.3f with a paired SE of %.4f "
            "and exact McNemar p=%.3g, which is not below %g. That is not evidence the arms are the "
            "same, and it is not a ranking; add items or runs before quoting either."
            % (n, len(a.runs), difference, report["paired_se"], report["p"], alpha))
    return report


def format_report(report):
    lines = [
        "arm %-12s %s=%-8s correct %6.3f over %d runs (%d records)"
        % (report["arm_a"], report["variable"], report["value_a"], report["accuracy_a"],
           report["runs"], report["records_a"]),
        "arm %-12s %s=%-8s correct %6.3f over %d runs (%d records)"
        % (report["arm_b"], report["variable"], report["value_b"], report["accuracy_b"],
           report["runs"], report["records_b"]),
    ]
    if report["b"] is None:
        lines.append("paired on %d items x %d runs: not computed"
                     % (report["items"], report["runs"]))
    else:
        lines.append(
            "paired on %d items x %d runs, variable %r: b=%d (%s right, %s wrong), c=%d (%s right, "
            "%s wrong)" % (report["items"], report["runs"], report["variable"], report["b"],
                           report["arm_a"], report["arm_b"], report["c"], report["arm_b"],
                           report["arm_a"]))
        lines.append("  difference %+.3f, paired SE %.4f, unpaired SE %.4f, exact McNemar p=%.3g"
                     % (report["difference"], report["paired_se"], report["unpaired_se"],
                        report["p"]))
    lines.append("verdict: " + report["verdict"])
    return "\n".join(lines)


# --------------------------------------------------------------------------------------------
# selftest: stubs with a known flip rate; no model, no network
# --------------------------------------------------------------------------------------------

def _items(count):
    prompts, answers = [], {}
    for index in range(count):
        text = "item-%03d" % index
        prompts.append({"id": str(index), "prompt": text, "expected": str(index * 7)})
        answers[text] = (str(index), str(index * 7))
    return prompts, answers


def selftest_statistics():
    # 40 items, arm A right everywhere, arm B right on 30: b=10, c=0 -> p = 2 * 2^-10 exactly.
    assert abs(mcnemar_exact(10, 0) - 2.0 / 1024.0) < 1e-15, mcnemar_exact(10, 0)
    # b=8, c=2 -> 2 * (1+10+45)/1024 = 112/1024
    assert abs(mcnemar_exact(8, 2) - 112.0 / 1024.0) < 1e-15, mcnemar_exact(8, 2)
    assert mcnemar_exact(0, 0) == 1.0
    # symmetric in b and c
    assert mcnemar_exact(3, 11) == mcnemar_exact(11, 3)
    # paired SE: b=10, c=2, n=100 -> var = (10 + 2 - 64/100)/10000
    assert abs(paired_se(10, 2, 100) - math.sqrt(0.001136)) < 1e-15, paired_se(10, 2, 100)
    # with no discordant pairs the paired SE is 0, which the paired formula can state and the
    # unpaired one cannot - the reason the paired form is the one used.
    assert paired_se(0, 0, 50) == 0.0
    # the unpaired formula is where the lab's "1.33-point" figure came from: two stacks at ~0.89
    # over 1,100 items each.
    recorded = unpaired_se(0.8853, 0.8970, 1100, 1100) * 100.0
    assert 1.20 < recorded < 1.50, recorded


def selftest_known_flip_rate():
    prompts, answers = _items(200)
    wrong = {str(index) for index in range(0, 200, 5)}      # 40 of 200 = 0.200 exactly
    base = StubResponder(answers)
    other = StubResponder(answers, wrong_ids=wrong)
    assert abs(other.expected_error_rate - 0.200) < 1e-12, other.expected_error_rate
    settings_a = Settings(arm="a", model="m", engine_build="b1", quant="q", kv="int8")
    settings_b = Settings(arm="b", model="m", engine_build="b1", quant="q", kv="f16")
    with _tempdir() as folder:
        run_arm(settings_a, prompts, 2, base, folder / "a.jsonl")
        run_arm(settings_b, prompts, 2, other, folder / "b.jsonl")
        report = compare(folder / "a.jsonl", folder / "b.jsonl", variable="kv")
    assert report["b"] == 40 and report["c"] == 0, (report["b"], report["c"])
    assert abs(report["accuracy_b"] - 0.800) < 1e-12, report["accuracy_b"]
    assert abs(report["accuracy_a"] - 1.000) < 1e-12, report["accuracy_a"]
    assert report["self_flips_a"] == [] and report["self_flips_b"] == []
    assert report["p"] < 1e-11, report["p"]
    assert report["verdict"].startswith("RESOLVED"), report["verdict"]
    # the realised discordance is the stub's own count, not a statistical approximation of it
    assert report["b"] / report["items"] == other.expected_error_rate


def selftest_self_flip_voids():
    prompts, answers = _items(100)
    flaky = StubResponder(answers, run_flip=0.5, seed=11)
    steady = StubResponder(answers)
    settings_a = Settings(arm="steady", model="m", engine_build="b1", quant="q", kv="int8")
    settings_b = Settings(arm="flaky", model="m", engine_build="b1", quant="q", kv="f16")
    with _tempdir() as folder:
        run_arm(settings_a, prompts, 4, steady, folder / "a.jsonl")
        run_arm(settings_b, prompts, 4, flaky, folder / "b.jsonl")
        report = compare(folder / "a.jsonl", folder / "b.jsonl")
    assert report["self_flips_a"] == [], report["self_flips_a"]
    assert len(report["self_flips_b"]) > 20, len(report["self_flips_b"])
    assert report["verdict"].startswith("VOID"), report["verdict"]
    assert report["b"] is None and report["p"] is None


def selftest_refuses_mismatched_items():
    prompts_a, answers_a = _items(6)
    prompts_b = list(prompts_a)
    prompts_b[-1] = {"id": "other-id", "prompt": "item-005", "expected": "35"}
    settings = Settings(arm="a", model="m", engine_build="b1", quant="q", kv="int8")
    other = Settings(arm="b", model="m", engine_build="b1", quant="q", kv="f16")
    with _tempdir() as folder:
        run_arm(settings, prompts_a, 1, StubResponder(answers_a), folder / "a.jsonl")
        run_arm(other, prompts_b, 1, StubResponder(answers_a), folder / "b.jsonl")
        try:
            compare(folder / "a.jsonl", folder / "b.jsonl")
        except CompareRefused as exc:
            message = str(exc)
            assert "other-id" in message and "item sets differ" in message, message
        else:
            raise AssertionError("comparing different item sets was allowed")


def selftest_refuses_unpaired_settings():
    prompts, answers = _items(10)
    settings = Settings(arm="a", model="m1", engine_build="b1", quant="q", kv="int8")
    other = Settings(arm="b", model="m2", engine_build="b1", quant="q", kv="f16")
    with _tempdir() as folder:
        run_arm(settings, prompts, 1, StubResponder(answers), folder / "a.jsonl")
        run_arm(other, prompts, 1, StubResponder(answers), folder / "b.jsonl")
        try:
            compare(folder / "a.jsonl", folder / "b.jsonl")
        except CompareRefused as exc:
            message = str(exc)
            assert "model" in message and "only 'kv' may differ" in message, message
        else:
            raise AssertionError("a second differing setting was accepted as the variable")


def selftest_refuses_bad_settings():
    cases = [
        (Settings(threads=16), "threads must be 1"),
        (Settings(temperature=0.7), "temperature must be 0"),
        (Settings(model="", engine_build="b1", quant="q", kv="int8"), "settings block does not name model"),
        (Settings(model="m", engine_build="", quant="q", kv="int8"),
         "settings block does not name engine_build"),
        (Settings(model="m", engine_build="b1", quant="", kv="int8"),
         "settings block does not name quant"),
        (Settings(model="m", engine_build="b1", quant="q", kv=""),
         "settings block does not name kv"),
    ]
    for settings, expected in cases:
        try:
            settings.validate()
        except Refused as exc:
            message = str(exc)
            assert message.startswith(expected), (expected, message)
        else:
            raise AssertionError("accepted a settings block it should refuse: %r" % (settings,))


def selftest_settings_per_request():
    prompts, answers = _items(3)
    settings = Settings(arm="a", model="m", engine_build="b12611", quant="q2_0", kv="int8",
                        ctx=32768, threads=1, seed=4321)
    stub = RecordingStub(answers)
    with _tempdir() as folder:
        path = folder / "a.jsonl"
        records = run_arm(settings, prompts, 3, stub, path)
        lines = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line]
    assert len(records) == 9 and len(lines) == 9, (len(records), len(lines))
    assert stub.seen_threads == {1}, stub.seen_threads
    shas = {record["settings_sha256"] for record in lines}
    assert len(shas) == 1 and shas == {settings.sha256()}, shas
    for record in lines:
        block = record["settings"]
        assert block["threads"] == 1 and block["engine_build"] == "b12611", block
        assert block["quant"] == "q2_0" and block["kv"] == "int8" and block["ctx"] == 32768, block
        assert record["prompt_sha256"] and record["answer_sha256"], record
        assert record["seed_sent"] == 4321 + record["run"], record
    assert sorted({record["run"] for record in lines}) == [0, 1, 2]
    # the round trip is the evidence: what the file holds is what the run produced
    assert [record["answer"] for record in lines] == [record["answer"] for record in records]


def selftest_resume_keeps_finished_items():
    prompts, answers = _items(4)
    settings = Settings(arm="a", model="m", engine_build="b1", quant="q", kv="int8")
    with _tempdir() as folder:
        path = folder / "a.jsonl"
        run_arm(settings, prompts[:2], 2, StubResponder(answers), path)
        first = len(path.read_text(encoding="utf-8").splitlines())
        run_arm(settings, prompts, 2, StubResponder(answers), path, resume=True)
        total = len(path.read_text(encoding="utf-8").splitlines())
    assert first == 4 and total == 8, (first, total)


def selftest_refuses_two_arms_one_file():
    prompts, answers = _items(2)
    settings = Settings(arm="a", model="m", engine_build="b1", quant="q", kv="int8")
    with _tempdir() as folder:
        path = folder / "a.jsonl"
        run_arm(settings, prompts, 1, StubResponder(answers), path)
        try:
            run_arm(Settings(arm="b", model="m", engine_build="b1", quant="q", kv="f16"),
                    prompts, 1, StubResponder(answers), path, resume=True)
        except Refused as exc:
            assert "one file is one arm" in str(exc), str(exc)
        else:
            raise AssertionError("a second arm was appended to an arm's evidence file")


def selftest_saturated_set_is_named():
    prompts, answers = _items(20)
    settings = Settings(arm="a", model="m", engine_build="b1", quant="q", kv="int8")
    other = Settings(arm="b", model="m", engine_build="b1", quant="q", kv="f16")
    with _tempdir() as folder:
        run_arm(settings, prompts, 2, StubResponder(answers), folder / "a.jsonl")
        run_arm(other, prompts, 2, StubResponder(answers), folder / "b.jsonl")
        report = compare(folder / "a.jsonl", folder / "b.jsonl")
    assert report["b"] == 0 and report["c"] == 0 and report["p"] == 1.0
    assert "saturated" in report["verdict"] and report["verdict"].startswith("NOT RESOLVED")


class _tempdir:
    """A scratch directory for one selftest, removed afterwards."""

    def __enter__(self):
        import tempfile
        self._holder = tempfile.TemporaryDirectory(prefix="repeats-selftest-")
        return Path(self._holder.name)

    def __exit__(self, *exc):
        self._holder.cleanup()
        return False


SELFTESTS = [
    ("statistics", selftest_statistics),
    ("known-flip-rate", selftest_known_flip_rate),
    ("self-flip-voids", selftest_self_flip_voids),
    ("refuses-mismatched-items", selftest_refuses_mismatched_items),
    ("refuses-unpaired-settings", selftest_refuses_unpaired_settings),
    ("refuses-bad-settings", selftest_refuses_bad_settings),
    ("settings-per-request", selftest_settings_per_request),
    ("resume-keeps-finished-items", selftest_resume_keeps_finished_items),
    ("refuses-two-arms-one-file", selftest_refuses_two_arms_one_file),
    ("saturated-set-is-named", selftest_saturated_set_is_named),
]


def selftest():
    failures = 0
    for name, function in SELFTESTS:
        try:
            # a selftest's own arms print their run lines; keep the PASS/FAIL column readable and
            # keep the printed evidence out of it
            with contextlib.redirect_stdout(io.StringIO()):
                function()
        except AssertionError as exc:
            failures += 1
            print("FAIL %-28s %s" % (name, exc))
        except Exception as exc:                       # a crash is a failure, named
            failures += 1
            print("FAIL %-28s %s: %s" % (name, type(exc).__name__, exc))
        else:
            print("PASS " + name)
    total = len(SELFTESTS)
    if failures:
        print("FAILED %d of %d checks" % (failures, total))
        return 1
    print("PASS all %d checks" % total)
    return 0


# --------------------------------------------------------------------------------------------
# command line
# --------------------------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="N runs at -t 1, a paired comparison, and the settings recorded per request.")
    parser.add_argument("--selftest", action="store_true",
                        help="assert the statistics and the refusals against stubs; no model")
    parser.add_argument("--run", action="store_true", help="run one arm against an endpoint")
    parser.add_argument("--compare", nargs=2, metavar=("A", "B"),
                        help="compare two arm evidence files as paired evidence")
    parser.add_argument("--variable", default="kv",
                        help="the one settings key allowed to differ between the arms (default kv)")
    parser.add_argument("--alpha", type=float, default=0.05)
    parser.add_argument("--prompts", help="JSONL of {id, prompt, expected}")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--out", help="JSONL evidence file for this arm")
    parser.add_argument("--arm", default="base", help="the label this file carries")
    parser.add_argument("--endpoint", default="http://127.0.0.1:8080")
    parser.add_argument("--model")
    parser.add_argument("--engine-build", dest="engine_build")
    parser.add_argument("--quant")
    parser.add_argument("--kv")
    parser.add_argument("--ctx", type=int, default=32768)
    parser.add_argument("--max-tokens", dest="max_tokens", type=int, default=2048)
    parser.add_argument("--seed", type=int, default=1234)
    parser.add_argument("--resume", action="store_true",
                        help="keep the (item, run) pairs already in --out instead of re-asking")
    args = parser.parse_args(argv)

    if args.selftest:
        return selftest()

    try:
        if args.compare:
            report = compare(args.compare[0], args.compare[1], variable=args.variable,
                             alpha=args.alpha)
            print(format_report(report))
            return 0 if not report["verdict"].startswith("VOID") else 1
        if args.run:
            missing = [name for name in ("prompts", "out", "model", "engine_build", "quant", "kv")
                       if not getattr(args, name)]
            if missing:
                raise Refused("--run needs %s" % ", ".join("--" + name.replace("_", "-")
                                                           for name in missing))
            settings = Settings(arm=args.arm, model=args.model,
                                engine_build=args.engine_build, quant=args.quant, kv=args.kv,
                                ctx=args.ctx, max_tokens=args.max_tokens, seed=args.seed,
                                endpoint=args.endpoint)
            prompts = load_prompts(args.prompts)
            run_arm(settings, prompts, args.runs, HttpResponder(), args.out, resume=args.resume)
            return 0
    except Refused as exc:
        print("REFUSED: %s" % exc, file=sys.stderr)
        return 2

    parser.print_usage(sys.stderr)
    print("REFUSED: name one of --selftest, --run or --compare", file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main())
