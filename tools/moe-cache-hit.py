#!/usr/bin/env python3
"""moe-cache-hit.py - parse the llama.cpp MoE cache clean-exit lines into hits, misses and hit rate.

Why this file exists: llama.cpp's `--metrics` endpoint has no expert-cache hit gauge, and the
MoE cache statistics are printed only when the context is freed on a clean exit
(`llama_moe_cache: ubatch <= 8: hits = ..., misses = ... (N on the CPU), hit rate = ...%,
uploaded = ... MiB` followed by `llama_moe_cache: large batches: N experts copied from the
cache, M MiB`). A force-stopped request server prints neither. docs/evidence/
expert-cache-hit-and-ttft.md records the measured lines; this tool is the parser.

Modes:
  --selftest      parse a synthetic clean-exit log, check the fields and hit-rate arithmetic,
                  and check that a log with no llama_moe_cache line is refused by name
  --parse LOG     read a llama-cli / llama-server log and print one JSON object on stdout

Output object (one line of JSON):
  hits                   int    ubatch <= 8 hits
  misses                 int    ubatch <= 8 misses (uploaded from the host)
  cpu_misses             int    of those misses, the ones served on the CPU
  hit_rate_pct           float  the engine's printed hit rate (percent)
  hit_rate_check_pct     float  hits / (hits + misses) recomputed from the counters
  uploaded_mib           float  MiB uploaded for the small-batch hits/misses
  large_batch_experts    int    experts copied from the cache for large batches
  large_batch_mib        float  MiB copied for large batches

The log may carry timestamp and log-level prefixes (`0.28.522.606 I llama_moe_cache: ...`) or
bare lines (`llama_moe_cache: ...`); the last counter pair in the file wins. A log with no
`llama_moe_cache: ubatch <= 8:` line (or no `large batches:` line) is a named refusal: the
tool exits non-zero and names the missing line on stderr.

Stdlib only.
"""
import argparse
import json
import os
import re
import sys
import tempfile

UBATCH_LINE = 'llama_moe_cache: ubatch <= 8:'
LARGE_LINE = 'llama_moe_cache: large batches:'

# The real llama.cpp log prefixes both lines with `llama_moe_cache: `; some excerpts (and the
# gate's synthetic log) carry `large batches:` without the prefix, so the prefix is optional.
UBATCH_RE = re.compile(
    r'(?:llama_moe_cache:\s+)?ubatch <= 8:\s+hits = (?P<hits>\d+),\s*'
    r'misses = (?P<misses>\d+)\s+\((?P<cpu_misses>\d+) on the CPU\),\s*'
    r'hit rate = (?P<hit_rate>[0-9.]+)%,\s*'
    r'uploaded = (?P<uploaded>[0-9.]+) MiB')
LARGE_RE = re.compile(
    r'(?:llama_moe_cache:\s+)?large batches:\s+(?P<experts>\d+) experts copied from the cache,\s*'
    r'(?P<mib>[0-9.]+) MiB')


class Refusal(Exception):
    """A log that does not carry the clean-exit MoE cache line; the message names the missing line."""


def parse_text(text, source='<log>'):
    """Parse a log's text into the MoE cache object; raise Refusal naming the missing line."""
    ubatch = None
    large = None
    ubatch_lineno = None
    large_lineno = None
    for lineno, line in enumerate(text.splitlines(), 1):
        m = UBATCH_RE.search(line)
        if m:
            ubatch = m
            ubatch_lineno = lineno
        m = LARGE_RE.search(line)
        if m:
            large = m
            large_lineno = lineno
    if ubatch is None:
        raise Refusal(
            '%s: missing line "%s hits = N, misses = N (N on the CPU), hit rate = N%%, '
            'uploaded = N MiB" - no clean context free was logged (a force-stopped server '
            'prints no llama_moe_cache line)' % (source, UBATCH_LINE))
    if large is None:
        raise Refusal(
            '%s: missing line "%s N experts copied from the cache, N MiB" - the ubatch line '
            'is present but the large-batch line is absent' % (source, LARGE_LINE))
    hits = int(ubatch.group('hits'))
    misses = int(ubatch.group('misses'))
    hit_rate = float(ubatch.group('hit_rate'))
    total = hits + misses
    recomputed = (100.0 * hits / total) if total else 0.0
    return {
        'hits': hits,
        'misses': misses,
        'cpu_misses': int(ubatch.group('cpu_misses')),
        'hit_rate_pct': hit_rate,
        'hit_rate_check_pct': round(recomputed, 4),
        'uploaded_mib': float(ubatch.group('uploaded')),
        'large_batch_experts': int(large.group('experts')),
        'large_batch_mib': float(large.group('mib')),
        'ubatch_line': ubatch_lineno,
        'large_batch_line': large_lineno,
        'source': source,
    }


def parse_file(path):
    with open(path, 'r', encoding='utf-8', errors='replace') as fh:
        return parse_text(fh.read(), source=path)


SELFTEST_LOG = [
    '0.06.451.308 I impl:      CUDA0 MoE cache size =  4095.56 MiB for 17280.00 MiB of host experts, 0% of the misses on the CPU',
    '0.28.506.257 I srv    operator(): cleaning up before exit...',
    '0.28.522.606 I llama_moe_cache: ubatch <= 8: hits = 31053, misses = 10868 (0 on the CPU), '
    'hit rate = 74.08%, uploaded = 18339.75 MiB',
    '0.28.522.610 I llama_moe_cache: large batches: 56277 experts copied from the cache, '
    '31655.81 MiB',
]

EXPECTED = {
    'hits': 31053,
    'misses': 10868,
    'cpu_misses': 0,
    'hit_rate_pct': 74.08,
    'uploaded_mib': 18339.75,
    'large_batch_experts': 56277,
    'large_batch_mib': 31655.81,
}


def selftest():
    fd, path = tempfile.mkstemp(prefix='moe-cache-selftest-', suffix='.log')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as fh:
            for line in SELFTEST_LOG:
                fh.write(line + '\n')
        got = parse_file(path)
        # A bare (timestamp-free) copy of the two lines must parse to the same numbers.
        bare_lines = [line[line.index('llama_moe_cache:'):] for line in SELFTEST_LOG[2:]]
        bare = parse_text('\n'.join(bare_lines), source='<bare>')
    finally:
        try:
            os.remove(path)
        except OSError:
            pass
    for key, expected in EXPECTED.items():
        value = got[key]
        if isinstance(expected, int):
            if value != expected:
                raise SystemExit('selftest: %s expected %r, got %r' % (key, expected, value))
        elif abs(value - expected) > 0.05:
            raise SystemExit('selftest: %s expected %r, got %r' % (key, expected, value))
    for key in ('hits', 'misses', 'hit_rate_pct', 'uploaded_mib',
                'large_batch_experts', 'large_batch_mib'):
        if bare[key] != got[key]:
            raise SystemExit('selftest: bare-prefix parse differs on %s: %r vs %r'
                             % (key, bare[key], got[key]))
    recomputed = 100.0 * got['hits'] / (got['hits'] + got['misses'])
    if abs(recomputed - got['hit_rate_pct']) > 0.1:
        raise SystemExit('selftest: printed hit rate %.2f disagrees with hits/(hits+misses) %.2f'
                         % (got['hit_rate_pct'], recomputed))
    # Refusal: a log with no llama_moe_cache line must name the missing line.
    try:
        parse_text('llama_model_load: 40 layers, q4_K\nslot print_timing: prompt eval time = 560.18 ms / 199 tokens\n',
                   source='<absent>')
    except Refusal as exc:
        if 'llama_moe_cache' not in str(exc):
            raise SystemExit('selftest: refusal does not name llama_moe_cache: %s' % exc)
    else:
        raise SystemExit('selftest: a log with no llama_moe_cache line was accepted')
    # Refusal: ubatch line present but the large-batch line missing names that line.
    try:
        parse_text(SELFTEST_LOG[2], source='<partial>')
    except Refusal as exc:
        if 'large batches' not in str(exc):
            raise SystemExit('selftest: partial refusal does not name large batches: %s' % exc)
    else:
        raise SystemExit('selftest: a log missing the large-batch line was accepted')
    print('selftest: OK', file=sys.stderr)
    print(json.dumps(got, sort_keys=True))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description='Parse llama.cpp MoE cache clean-exit lines')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--parse', metavar='LOG')
    args = ap.parse_args(argv)
    try:
        if args.selftest:
            return selftest()
        if args.parse:
            print(json.dumps(parse_file(args.parse), sort_keys=True))
            return 0
    except Refusal as exc:
        print('moe-cache-hit: REFUSED - %s' % exc, file=sys.stderr)
        return 2
    except OSError as exc:
        print('moe-cache-hit: error: %s' % exc, file=sys.stderr)
        return 2
    ap.error('choose one of --selftest or --parse LOG')


if __name__ == '__main__':
    sys.exit(main())
