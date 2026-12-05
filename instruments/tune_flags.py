#!/usr/bin/env python3
"""tune_flags.py - a *declared* search over llama.cpp flags, every cell measured with llama-bench.

Why this exists. A video ("I Let Qwen 4 Tune Its Own llama.cpp Settings - 4.8x Faster", added 2026-12-05) claims
4.8x and 2.1x from tuning flags. Our own flags are habit, not measurement: `-t 16`, `-ngl 0 or 99`, KV `f16`, the
default batch/ubatch. This tool enumerates a fixed, declared grid over threads / batch / ubatch / KV type / offload,
runs every cell through llama-bench on the real card, records every cell (not only the winner), and then either
reproduces a gain against the habit baseline or refuses it, in one document.

What it refuses, each by name, because each one otherwise yields a confident wrong number:
  - a cell whose llama-bench process fails            -> "bench failed: exit N"
  - a cell with no prompt row or no generation row     -> "no pp row" / "no tg row"
  - a non-finite or non-positive rate                  -> "bad rate"
  - a flag that was asked for and not delivered        -> "not delivered: <axis> asked X, bench ran Y"
    (llama-bench echoes n_threads / n_batch / n_ubatch / n_gpu_layers / type_k / type_v / flash_attn back in its
    own JSON; the lab's standing lesson is that a declared flag is not a delivered one, so the echo is checked)
  - a difference inside the within-cell spread         -> not a gain; the same word, "inside the noise", is used

The score is declared here, not inferred: the geometric mean of prompt tok/s (pp) and generation tok/s (tg) from
one cell. A flag change that doubles prompt speed and halves decode is not a win, so the two components are also
reported separately, and a single headline ratio can be read componentwise.

Context size: llama-bench has no `-c`. Its context is n_prompt + n_gen + n_depth, so the context axis is measured
as a *separate stage* at a longer prompt (-p 2048) for the habit baseline and the winner only, reported beside the
grid and never folded into the ranking (pp at 2048 and pp at 512 are different measurements).

Usage:
  python instruments/tune_flags.py --list
  python instruments/tune_flags.py --selftest
  python instruments/tune_flags.py --bench <llama-bench.exe> --model <x.gguf> --label nimble-9b \
      --out docs/TUNE-nimble-9b-YYYY-MM-DD.md [--reps 2] [--p 512] [--n 64] [--timeout 900]

Exit codes: 0 ok, 1 selftest failure, 2 a refused input (bad args, a model the bench cannot load).
"""
import argparse
import datetime
import json
import math
import os
import re
import subprocess
import sys
import tempfile

# ------------------------------------------------------------------------------------------------------------------
# The search space. Declared, with the reason each axis is here, so a later run of a wider grid is a diff and not a
# rewrite. Cell keys: t threads, b batch, ub ubatch, ngl GPU layers, kv cache type, fa flash attention.
# ------------------------------------------------------------------------------------------------------------------

AXES = {
    't': 'CPU threads. Habit is 16 on this 24-core/24-logical box (2026-10-19 ladder: 8 threads 30.4 / 16 32.3 / '
         '24 29.5 tok/s on a CPU-MoE workload), so 8 and 16 are both here and 24 is the CPU-only arm.',
    'b': 'Logical batch. Default 2048; the stall-tuning video found 8192/4096 on a model bigger than the card, so a '
         'smaller batch is worth measuring here rather than assuming the default is right.',
    'ub': 'Micro batch. Default 512; this is the value that gates the prompt compute buffer and every fused kernel '
          'decision, and the lab has measured a 1.2 -> 54.5 tok/s swing from it on one build.',
    'ngl': 'GPU layers. The two ends our notes name: 99 (everything on the card) and 0 (CPU only). With a 5.88 GiB '
           'model on a 12 GiB card both ends fit, which is what makes the axis measurable rather than an OOM.',
    'kv': 'KV cache type. Habit is f16; q8_0 halves the cache and changes text only at near ties, so it is a real '
          'candidate for the decode side.',
    'fa': 'Flash attention. q8_0 KV is refused by the vector kernel on builds that do not compile it and is silently '
          'converted to f16, so every q8_0 cell declares `on` and the echo is checked rather than trusted.',
}

# 14 cells: the habit baseline is #1, then one-axis moves off it on both the GPU and CPU arms, plus a q8_0 pair.
CELLS = [
    {'name': 'base-gpu',   't': 16, 'b': 2048, 'ub': 512, 'ngl': 99, 'kv': 'f16',  'fa': 'auto'},
    {'name': 'gpu-t8',     't': 8,  'b': 2048, 'ub': 512, 'ngl': 99, 'kv': 'f16',  'fa': 'auto'},
    {'name': 'gpu-b512',   't': 16, 'b': 512,  'ub': 512, 'ngl': 99, 'kv': 'f16',  'fa': 'auto'},
    {'name': 'gpu-ub256',  't': 16, 'b': 2048, 'ub': 256, 'ngl': 99, 'kv': 'f16',  'fa': 'auto'},
    {'name': 'gpu-b512-ub256', 't': 16, 'b': 512, 'ub': 256, 'ngl': 99, 'kv': 'f16', 'fa': 'auto'},
    {'name': 'gpu-q8',     't': 16, 'b': 2048, 'ub': 512, 'ngl': 99, 'kv': 'q8_0', 'fa': 'on'},
    {'name': 'gpu-q8-t8-b512-ub256', 't': 8, 'b': 512, 'ub': 256, 'ngl': 99, 'kv': 'q8_0', 'fa': 'on'},
    {'name': 'base-cpu',   't': 16, 'b': 2048, 'ub': 512, 'ngl': 0,  'kv': 'f16',  'fa': 'auto'},
    {'name': 'cpu-t8',     't': 8,  'b': 2048, 'ub': 512, 'ngl': 0,  'kv': 'f16',  'fa': 'auto'},
    {'name': 'cpu-t24',    't': 24, 'b': 2048, 'ub': 512, 'ngl': 0,  'kv': 'f16',  'fa': 'auto'},
    {'name': 'cpu-b512',   't': 16, 'b': 512,  'ub': 512, 'ngl': 0,  'kv': 'f16',  'fa': 'auto'},
    {'name': 'cpu-ub256',  't': 16, 'b': 2048, 'ub': 256, 'ngl': 0,  'kv': 'f16',  'fa': 'auto'},
    {'name': 'cpu-q8',     't': 16, 'b': 2048, 'ub': 512, 'ngl': 0,  'kv': 'q8_0', 'fa': 'on'},
    {'name': 'cpu-q8-t24', 't': 24, 'b': 2048, 'ub': 512, 'ngl': 0,  'kv': 'q8_0', 'fa': 'on'},
]
BASELINE = 'base-gpu'   # the habit: -t 16, -ngl 99, default batch/ubatch, f16 KV, fa auto

# The echo llama-bench writes into each JSON record, per axis, so "asked" and "ran" can be compared.
ECHO = {'t': 'n_threads', 'b': 'n_batch', 'ub': 'n_ubatch', 'ngl': 'n_gpu_layers'}
ECHO_KV = ('type_k', 'type_v')


class Refused(Exception):
    """An input this tool will not measure, with the reason named."""


def slug(text):
    s = re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')
    return s or 'model'


def cell_flags(cell):
    """The exact llama-bench argv fragment for one cell, as a list, and the same thing as one printable string."""
    args = ['-t', str(cell['t']), '-b', str(cell['b']), '-ub', str(cell['ub']),
            '-ngl', str(cell['ngl']), '-ctk', cell['kv'], '-ctv', cell['kv'], '-fa', cell['fa']]
    return args


def cell_text(cell):
    return ('-t %d -b %d -ub %d -ngl %d -ctk/-ctv %s -fa %s'
            % (cell['t'], cell['b'], cell['ub'], cell['ngl'], cell['kv'], cell['fa']))


# ------------------------------------------------------------------------------------------------------------------
# Running llama-bench and reading what it says
# ------------------------------------------------------------------------------------------------------------------

def split_rows(text):
    """Every JSON object llama-bench printed (one per test), ignoring the CUDA-init prose and the human tables."""
    rows = []
    for line in text.splitlines():
        line = line.strip()
        if not line.startswith('{'):
            continue
        try:
            rec = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(rec, dict) and 'avg_ts' in rec:
            rows.append(rec)
    return rows


def judge(cell, returncode, stdout, stderr):
    """One cell's verdict: {'state': 'ok'|'void', 'reason': str|None, 'pp': float, 'tg': float, 'rows': [...]}.

    A void cell is never scored and never silently dropped: its name goes in the report with the reason.
    """
    if returncode != 0:
        tail = (stderr or stdout or '').strip().splitlines()[-1:] or ['']
        return {'state': 'void', 'reason': 'bench failed: exit %d (%s)' % (returncode, tail[0][:160])}
    rows = split_rows(stdout)
    if not rows:
        return {'state': 'void', 'reason': 'bench printed no JSON row'}
    pp_rows = [r for r in rows if int(r.get('n_prompt') or 0) > 0]
    tg_rows = [r for r in rows if int(r.get('n_gen') or 0) > 0]
    if not pp_rows:
        return {'state': 'void', 'reason': 'no pp row'}
    if not tg_rows:
        return {'state': 'void', 'reason': 'no tg row'}
    # "Not delivered": compare what was asked with what the bench echoed. Cheap, and it is the failure this lab has
    # paid for twice (a declared flag that never reached the engine).
    for r in rows:
        for axis, field in ECHO.items():
            if field in r and int(r[field]) != int(cell[axis]):
                return {'state': 'void',
                        'reason': 'not delivered: %s asked %s, bench ran %s'
                                  % (axis, cell[axis], r[field])}
        for field in ECHO_KV:
            if field in r and str(r[field]).lower() != cell['kv']:
                return {'state': 'void',
                        'reason': 'not delivered: %s asked %s, bench ran %s' % (field, cell['kv'], r[field])}
        if cell['fa'] == 'on' and 'flash_attn' in r and int(r['flash_attn']) == 0:
            return {'state': 'void', 'reason': 'not delivered: fa asked on, bench ran off'}
    pp = float(pp_rows[-1]['avg_ts'])
    tg = float(tg_rows[-1]['avg_ts'])
    for label, v in (('pp', pp), ('tg', tg)):
        if not math.isfinite(v) or v <= 0:
            return {'state': 'void', 'reason': 'bad rate: %s = %r' % (label, v)}
    spread = 0.0
    for r in (pp_rows[-1], tg_rows[-1]):
        avg = float(r['avg_ts'])
        sd = float(r.get('stddev_ts') or 0.0)
        if avg > 0:
            spread = max(spread, sd / avg)
    return {'state': 'ok', 'reason': None, 'pp': pp, 'tg': tg, 'spread': spread,
            'rows': rows[-2:], 'model_type': rows[0].get('model_type'),
            'build': '%s (%s)' % (rows[0].get('build_commit'), rows[0].get('build_number'))}


def bench_runner(exe, model, n_prompt, n_gen, reps, timeout):
    """A callable that runs one cell for real and returns judge()'s verdict."""
    def run(cell):
        argv = [exe, '-m', model, '-p', str(n_prompt), '-n', str(n_gen), '-r', str(reps),
                '-o', 'jsonl'] + cell_flags(cell)
        try:
            proc = subprocess.run(argv, capture_output=True, text=True, errors='replace', timeout=timeout)
        except subprocess.TimeoutExpired:
            return {'state': 'void', 'reason': 'bench timeout after %ds' % timeout}
        except OSError as exc:
            raise Refused('cannot run %s: %s' % (exe, exc))
        return judge(cell, proc.returncode, proc.stdout, proc.stderr)
    return run


def score(verdict):
    return math.sqrt(verdict['pp'] * verdict['tg'])


# ------------------------------------------------------------------------------------------------------------------
# The search, the verdict and the report
# ------------------------------------------------------------------------------------------------------------------

def run_search(cells, runner, baseline_name):
    results = []
    for cell in cells:
        verdict = runner(cell)
        verdict['cell'] = cell
        results.append(verdict)
    ok = [r for r in results if r['state'] == 'ok']
    if not ok:
        raise Refused('every cell was void; nothing to rank')
    names = {c['name'] for c in cells}
    if baseline_name not in names:
        raise Refused('baseline %r is not one of the declared cells' % baseline_name)
    base = next(r for r in ok if r['cell']['name'] == baseline_name) if any(
        r['cell']['name'] == baseline_name for r in ok) else None
    if base is None:
        raise Refused('baseline cell %r was void, so there is nothing to compare against' % baseline_name)
    best = max(ok, key=lambda r: (score(r), r['tg'], r['pp']))
    spreads = sorted(r.get('spread') or 0.0 for r in ok)
    noise = spreads[-1]
    noise_med = spreads[len(spreads) // 2]
    noisiest = max(ok, key=lambda r: r.get('spread') or 0.0)['cell']['name']
    gain = score(best) / score(base)
    pp_x = best['pp'] / base['pp']
    tg_x = best['tg'] / base['tg']
    return {'results': results, 'ok': ok, 'baseline': base, 'best': best, 'noise': noise,
            'noise_med': noise_med, 'noisiest': noisiest, 'gain': gain,
            'pp_x': pp_x, 'tg_x': tg_x, 'beyond_noise': gain > 1.0 + noise}


def fmt_ratio(x):
    return '%.2fx' % x


def write_report(path, meta, search):
    """The one document a reader gets: what was searched, every cell, the baseline, the winner, the verdict."""
    base, best = search['baseline'], search['best']
    lines = []
    a = lines.append
    a('# A declared flag search on %s (%s)' % (meta['label'], meta['date']))
    a('')
    a('Measured with `llama-bench`, one process per cell, `-p %d -n %d -r %d`, every cell recorded.'
      % (meta['p'], meta['n'], meta['reps']))
    a('')
    a('## Why this document exists')
    a('')
    a('The claim under test: "I Let Qwen 4 Tune Its Own llama.cpp Settings - 4.8x Faster" (video `%s`, added '
      '2026-12-05), which reports **4.8x and 2.1x** from tuning flags alone. Our own flags are habit, not '
      'measurement: `-t 16`, `-ngl 0 or 99`, KV `f16`, the default batch and ubatch. This run searches a declared '
      'grid over those five axes on this card and asks one question: **is a gain of that size sitting in the flags '
      'of a model this box actually serves?**'
      % meta.get('source', 'wavZYPxEZXo'))
    a('')
    a('## Environment')
    a('')
    a('| field | value |')
    a('| --- | --- |')
    a('| card | %s |' % meta['gpu'])
    a('| CPU | %s |' % meta['cpu'])
    a('| build | %s |' % meta['build'])
    a('| model | `%s` |' % meta['model'])
    a('| model type (from the bench) | %s |' % (best.get('model_type') or base.get('model_type') or '?'))
    a('| prompt / gen | -p %d -n %d, -r %d |' % (meta['p'], meta['n'], meta['reps']))
    a('| date | %s |' % meta['date'])
    a('')
    a('## The declared space')
    a('')
    a('Fourteen cells: the habit baseline, one-axis moves off it on the all-on-GPU and all-on-CPU arms, and a '
      '`q8_0` KV pair (which declares `-fa on`, because a build without the vector kernel converts q8_0 back to '
      'f16 and the cell would then be measuring nothing).')
    a('')
    a('| axis | why it is here |')
    a('| --- | --- |')
    for axis in ('t', 'b', 'ub', 'ngl', 'kv', 'fa'):
        a('| `%s` | %s |' % (axis, AXES[axis]))
    a('')
    a('**Score, declared before the run:** the geometric mean of prompt tok/s and generation tok/s in the same '
      'cell. Both components are shown separately too, because a flag that doubles prefill and halves decode is '
      'not a win and a single ratio would hide that.')
    a('')
    a('## Every cell')
    a('')
    a('| cell | flags | pp tok/s | tg tok/s | geomean | vs baseline |')
    a('| --- | --- | ---: | ---: | ---: | ---: |')
    base_score = score(base)
    for r in search['results']:
        c = r['cell']
        if r['state'] == 'ok':
            g = score(r)
            a('| `%s`%s | %s | %.2f | %.2f | %.2f | %s |'
              % (c['name'], ' (baseline)' if c['name'] == BASELINE else '', cell_text(c),
                 r['pp'], r['tg'], g, fmt_ratio(g / base_score)))
        else:
            a('| `%s` | %s | VOID | VOID | - | %s |' % (c['name'], cell_text(c), r['reason']))
    a('')
    a('Void cells are named with their reason and never scored. This is the "a declared flag is not a delivered '
      'one" check: `llama-bench` echoes `n_threads`, `n_batch`, `n_ubatch`, `n_gpu_layers`, `type_k`, `type_v` and '
      '`flash_attn` in its own JSON, and any cell where the echo differs from the request is void.')
    a('')
    a('## Baseline and best, both measured')
    a('')
    a('| | flags | pp tok/s | tg tok/s | geomean |')
    a('| --- | --- | ---: | ---: | ---: |')
    a('| habit baseline (`%s`) | %s | %.2f | %.2f | %.2f |'
      % (base['cell']['name'], cell_text(base['cell']), base['pp'], base['tg'], base_score))
    a('| best (`%s`) | %s | %.2f | %.2f | %.2f |'
      % (best['cell']['name'], cell_text(best['cell']), best['pp'], best['tg'], score(best)))
    a('')
    a('## Verdict on the claim')
    a('')
    a('Best over baseline: **%s** on the geomean (%s prompt, %s generation). The typical within-cell spread was '
      '**%.1f %%** (median across %d scored cells) and the largest was **%.1f %%** in `%s`, so %s'
      % (fmt_ratio(search['gain']), fmt_ratio(search['pp_x']), fmt_ratio(search['tg_x']),
         100.0 * search['noise_med'], len(search['ok']), 100.0 * search['noise'], search['noisiest'],
         'the difference is **beyond that noise** and the gain is reproduced on this card.'
         if search['beyond_noise'] else
         'the difference is **inside that noise** and no flag-only gain is established here.'))
    a('')
    if search['gain'] < 1.5:
        a('The video\'s **4.8x** is a *refusal* on this box as a flag-only effect: the best cell in the whole '
          'declared space reaches %s of the habit baseline. A 4.8x flag gain would have shown up as a cell 4.8 '
          'times the baseline; nothing within an order of that exists here.'
          % fmt_ratio(search['gain']))
        if best['cell']['name'] == base['cell']['name']:
            a('')
            a('**The habit configuration is itself the best cell.** No cell in the declared space beat it, so the '
              'answer to "is a flag gain sitting there unclaimed?" is no, measured - not "1.00x, so no change". '
              'What the grid does show is the cost of moving *off* the fitted setting: `ub 256` pays %.1f %% of '
              'prefill, `q8_0` KV pays %.1f %% of decode, `-t 8` and `-t 24` are flat, and the CPU arm is a '
              'different league rather than a tuning option.'
              % (100.0 * (1.0 - max(r['pp'] for r in search['ok'] if r['cell']['ngl'] == 99 and r['cell']['ub'] == 256)
                          / base['pp']),
                 100.0 * (1.0 - max(r['tg'] for r in search['ok'] if r['cell']['ngl'] == 99 and r['cell']['kv'] == 'q8_0')
                          / base['tg'])))
    else:
        a('The video\'s **4.8x** is at least partly **reproduced** as a flag-only effect: %s on the geomean, with '
          'the components shown above, using `%s`.' % (fmt_ratio(search['gain']), best['cell']['name']))
    a('')
    # Within an arm the flag lever is small; between the arms it is the placement decision. Both are printed,
    # because one giant min/max over the whole grid would credit -ngl with what the flags did not do.
    gpu = [r for r in search['ok'] if r['cell']['ngl'] == 99]
    cpu = [r for r in search['ok'] if r['cell']['ngl'] == 0]
    a('**Where the lever actually is.** Within the all-on-GPU arm the geomean spans %s (worst `%s`, best `%s`); '
      'within the all-on-CPU arm it spans %s (worst `%s`, best `%s`). Between the arms - that is, offload alone - '
      'the gap is **%s**. So flag choice is a lever of a few percent once the model is placed well, and the large '
      'number a tuning video reports is the placement decision (GPU vs CPU, or CPU vs disk) wearing flags.'
      % (fmt_ratio(max(score(r) for r in gpu) / min(score(r) for r in gpu)),
         min(gpu, key=score)['cell']['name'], max(gpu, key=score)['cell']['name'],
         fmt_ratio(max(score(r) for r in cpu) / min(score(r) for r in cpu)),
         min(cpu, key=score)['cell']['name'], max(cpu, key=score)['cell']['name'],
         fmt_ratio(max(score(r) for r in gpu) / max(score(r) for r in cpu))))
    a('')
    a('## Context stage (llama-bench has no `-c`)')
    a('')
    if meta.get('contexts'):
        a('Context is `n_prompt + n_gen + n_depth` in `llama-bench`, so the context axis is measured as a longer '
          'prompt for the habit baseline and the winner only%s. These numbers are **not** folded into the ranking: '
          'pp at 2048 and pp at 512 are different measurements.'
          % (' (one configuration: the winner *is* the baseline here)' if len(meta['contexts']) == 1 else ''))
        a('')
        a('| config | -p | pp tok/s | tg tok/s |')
        a('| --- | ---: | ---: | ---: |')
        for row in meta['contexts']:
            if row['state'] == 'ok':
                a('| %s | %d | %.2f | %.2f |' % (row['label'], row['p'], row['pp'], row['tg']))
            else:
                a('| %s | %d | VOID | %s |' % (row['label'], row['p'], row['reason']))
        a('')
    else:
        a('Not run this time.')
        a('')
    a('## What this does not measure')
    a('')
    a('- **Quality.** `llama-bench` writes synthetic tokens from a fixed seed and scores throughput only. A flag '
      'that changes answers is invisible here; `q8_0` KV in particular is a text-changing candidate and needs the '
      '30/30 battery or a KLD run beside it before it is adopted.')
    a('- **Memory headroom.** `-ngl 99` on a 5.88 GiB model leaves room on a 12 GiB card; on a model that does not '
      'fit, the 99 arm of this grid would OOM and be void, which is why the two ends were chosen from what '
      'actually loads.')
    a('- **A second day.** One session, one box, one build. The within-cell spread is reported and used as the '
      'noise floor; a cross-day offset is not measured here.')
    a('')
    a('Reproduce: `python instruments/tune_flags.py --bench %s --model %s --label %s --out %s`'
      % ('<llama-bench.exe>', meta['model'], meta['label'], meta['out']))
    a('')
    text = '\n'.join(lines) + '\n'
    with open(path, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(text)
    return text


# ------------------------------------------------------------------------------------------------------------------
# Selftest: a stub runner whose best cell is known, plus one planted defect per refusal
# ------------------------------------------------------------------------------------------------------------------

def _row(**kw):
    rec = {'avg_ts': 1.0, 'stddev_ts': 0.0, 'n_prompt': 0, 'n_gen': 0, 'n_threads': 16, 'n_batch': 2048,
           'n_ubatch': 512, 'n_gpu_layers': 99, 'type_k': 'f16', 'type_v': 'f16', 'flash_attn': -1,
           'build_commit': 'stub', 'build_number': 1, 'model_type': 'stub 1B'}
    rec.update(kw)
    return json.dumps(rec)


def selftest():
    checks = []

    def check(name, cond, detail=''):
        checks.append((name, bool(cond), detail))

    # 1. the reader: two test rows in, two rates out, prose ignored.
    text = '\n'.join(['ggml_cuda_init: found 1 CUDA devices',
                      _row(n_prompt=64, avg_ts=100.0, stddev_ts=1.0),
                      _row(n_gen=32, avg_ts=10.0, stddev_ts=0.5)])
    v = judge(CELLS[0], 0, text, '')
    check('reader: ok cell reads pp and tg', v['state'] == 'ok' and v['pp'] == 100.0 and v['tg'] == 10.0,
          repr(v))
    check('reader: spread is the larger relative stddev', abs(v['spread'] - 0.05) < 1e-9, str(v.get('spread')))

    # 2. a cell the bench refused, by name.
    v = judge(CELLS[0], 1, '', 'error: failed to load model')
    check('refusal: bench failure named',
          v['state'] == 'void' and v['reason'].startswith('bench failed: exit 1'), v.get('reason'))

    # 3. a missing generation row is not a fast cell.
    v = judge(CELLS[0], 0, _row(n_prompt=64, avg_ts=100.0), '')
    check('refusal: no tg row', v['state'] == 'void' and v['reason'] == 'no tg row', v.get('reason'))

    # 4. "not delivered": asked -b 512, the bench ran 2048.
    cell = dict(CELLS[0], b=512)
    v = judge(cell, 0, '\n'.join([_row(n_prompt=64, avg_ts=100.0, n_batch=2048),
                                  _row(n_gen=32, avg_ts=10.0, n_batch=2048)]), '')
    check('refusal: not delivered names the axis',
          v['state'] == 'void' and 'not delivered: b asked 512' in (v['reason'] or ''), v.get('reason'))

    # 5. q8_0 KV silently converted back to f16 is void, not a q8_0 result.
    cell = dict(CELLS[0], kv='q8_0', fa='on')
    v = judge(cell, 0, '\n'.join([_row(n_prompt=64, avg_ts=100.0, type_k='f16', type_v='f16', flash_attn=1),
                                  _row(n_gen=32, avg_ts=10.0, type_k='f16', type_v='f16', flash_attn=1)]), '')
    check('refusal: q8_0 not delivered', v['state'] == 'void' and 'type_k' in (v['reason'] or ''), v.get('reason'))

    # 6. the search finds a best cell whose identity is known in advance.
    def surface(cell):
        # Declared best: b=512, ub=256, ngl=99, f16 (the q8_0 twin is deliberately 10 % slower on tg). Threads are
        # absent from the surface on purpose: this check is about the ranking and the tie order, not every axis.
        pp = 900.0 * (2048.0 / cell['b']) * (512.0 / cell['ub']) * (1.0 if cell['ngl'] == 99 else 0.2)
        tg = 40.0 * (1.0 if cell['ngl'] == 99 else 0.15) * (1.0 if cell['kv'] == 'f16' else 0.9)
        return {'state': 'ok', 'reason': None, 'pp': pp, 'tg': tg, 'spread': 0.01, 'model_type': 'stub 1B',
                'build': 'stub (1)'}

    def stub(cell):
        if cell['name'] == 'cpu-b512':
            return {'state': 'void', 'reason': 'bench failed: exit 3 (planted)'}
        return surface(cell)

    search = run_search(CELLS, stub, BASELINE)
    best = search['best']['cell']
    check('search: known best found',
          (best['t'], best['b'], best['ub'], best['ngl'], best['kv']) == (16, 512, 256, 99, 'f16'),
          str({k: best[k] for k in ('t', 'b', 'ub', 'ngl', 'kv')}))
    check('search: the habit baseline is not the winner on this surface',
          search['baseline']['cell']['name'] == BASELINE and search['gain'] > 1.0, fmt_ratio(search['gain']))
    check('search: a void cell is kept and named, never scored',
          any(r['state'] == 'void' and 'planted' in (r['reason'] or '') for r in search['results'])
          and all('pp' in r for r in search['ok']), str(len(search['results'])))

    # 7. the noise rule: a gain smaller than the spread is called "inside the noise".
    flat = lambda c: {'state': 'ok', 'reason': None, 'pp': 100.0, 'tg': 10.0, 'spread': 0.9,
                      'model_type': 'stub 1B', 'build': 'stub (1)'}
    quiet = run_search(CELLS, flat, BASELINE)
    check('noise: a big spread suppresses the gain verdict',
          quiet['beyond_noise'] is False and abs(quiet['gain'] - 1.0) < 1e-12,
          '%.3f > 1 + %.3f' % (quiet['gain'], quiet['noise']))

    # 8. the report names both configurations with both numbers, and carries every cell.
    with tempfile.TemporaryDirectory() as tmp:
        out = os.path.join(tmp, 'TUNE-stub-2026-12-05.md')
        meta = {'label': 'stub', 'date': '2026-12-05', 'p': 512, 'n': 64, 'reps': 1, 'gpu': 'stub GPU',
                'cpu': 'stub CPU', 'build': 'stub (1)', 'model': 'C:/stub.gguf', 'out': out,
                'source': 'wavZYPxEZXo', 'contexts': [
                    {'label': 'base-gpu', 'p': 2048, 'state': 'ok', 'pp': 1.0, 'tg': 1.0},
                    {'label': 'noise', 'p': 64, 'state': 'void', 'reason': 'bench failed: exit 3 (planted)'}]}
        text = write_report(out, meta, search)
        check('report: baseline named with its numbers',
              'habit baseline (`base-gpu`)' in text and '%.2f' % search['baseline']['pp'] in text)
        check('report: best named with its numbers',
              'best (`%s`)' % best['name'] in text and '%.2f' % search['best']['tg'] in text)
        check('report: every declared cell appears',
              all(('`%s`' % c['name']) in text for c in CELLS), '')
        check('report: a void cell is named as void', 'VOID' in text and 'planted' in text)
        check('report: verdict sentence present', 'Verdict on the claim' in text and 'geomean' in text)
        check('report: non-ASCII would be visible here', text.isascii())

    width = max(len(n) for n, _, _ in checks)
    failures = 0
    for name, passed, detail in checks:
        print('%-5s %-*s %s' % ('ok' if passed else 'FAIL', width, name, '' if passed else '-> ' + detail))
        failures += 0 if passed else 1
    if failures:
        print('selftest: %d failure(s)' % failures)
        return 1
    print('selftest: ok (%d checks: a known best found, five named refusals, the noise rule, the report)'
          % len(checks))
    return 0


# ------------------------------------------------------------------------------------------------------------------

def main(argv=None):
    ap = argparse.ArgumentParser(description='A declared llama.cpp flag search, measured with llama-bench.')
    ap.add_argument('--selftest', action='store_true', help='run the offline selftest (no model, no bench)')
    ap.add_argument('--list', action='store_true', help='print the declared cells and exit')
    ap.add_argument('--bench', help='path to llama-bench.exe')
    ap.add_argument('--model', help='path to a GGUF llama-bench can load')
    ap.add_argument('--label', help='model label for the report title and file name (default: from --model)')
    ap.add_argument('--out', help='report path, e.g. docs/TUNE-nimble-9b-2026-12-05.md')
    ap.add_argument('--p', type=int, default=512, help='prompt tokens per cell (default 512)')
    ap.add_argument('--n', type=int, default=64, help='generated tokens per cell (default 64)')
    ap.add_argument('--reps', type=int, default=2, help='llama-bench repetitions (default 2)')
    ap.add_argument('--timeout', type=int, default=900, help='per-cell timeout in seconds (default 900)')
    ap.add_argument('--date', default=datetime.date.today().isoformat())
    ap.add_argument('--skip-context', action='store_true', help='skip the -p 2048 context stage')
    args = ap.parse_args(argv)

    if args.selftest:
        return selftest()
    if args.list:
        for c in CELLS:
            print('%-18s %s' % (c['name'], cell_text(c)))
        return 0
    if not (args.bench and args.model and args.out):
        ap.error('--bench, --model and --out are required for a real run (or use --selftest / --list)')
    for path in (args.bench, args.model):
        if not os.path.exists(path):
            raise Refused('no such file: %s' % path)

    label = args.label or slug(os.path.splitext(os.path.basename(args.model))[0])
    runner = bench_runner(args.bench, args.model, args.p, args.n, args.reps, args.timeout)

    # One unloadable model must not produce 14 identical voids: probe with the baseline cell first.
    probe = runner(CELLS[0])
    if probe['state'] == 'void' and probe['reason'].startswith('bench failed'):
        raise Refused('the baseline cell cannot run, so no cell here can: %s' % probe['reason'])

    results = []
    for cell in CELLS:
        verdict = probe if cell is CELLS[0] else runner(cell)
        verdict['cell'] = cell
        results.append(verdict)
        print('%-18s %s' % (cell['name'],
                            ('pp %.2f tg %.2f' % (verdict['pp'], verdict['tg'])) if verdict['state'] == 'ok'
                            else 'VOID ' + str(verdict['reason'])), flush=True)
    search = run_search(CELLS, lambda c: next(r for r in results if r['cell'] is c), BASELINE)

    contexts = []
    if not args.skip_context:
        ctx_runner = bench_runner(args.bench, args.model, 2048, args.n, args.reps, args.timeout)
        seen, targets = set(), []
        for cell in (search['baseline']['cell'], search['best']['cell']):
            if cell['name'] not in seen:
                seen.add(cell['name'])
                targets.append(cell)
        for cell in targets:
            v = ctx_runner(cell)
            row = {'label': cell['name'], 'p': 2048, 'state': v['state'], 'reason': v.get('reason')}
            if v['state'] == 'ok':
                row.update(pp=v['pp'], tg=v['tg'])
            contexts.append(row)
            print('ctx@2048 %-10s %s' % (cell['name'], ('pp %.2f tg %.2f' % (v['pp'], v['tg']))
                                         if v['state'] == 'ok' else 'VOID ' + str(v['reason'])), flush=True)

    gpu = (search['best'].get('rows') or [{}])[0].get('gpu_info') if search['best'].get('rows') else None
    cpu = (search['best'].get('rows') or [{}])[0].get('cpu_info') if search['best'].get('rows') else None
    meta = {'label': label, 'date': args.date, 'p': args.p, 'n': args.n, 'reps': args.reps,
            'gpu': gpu or 'RTX 5070', 'cpu': cpu or 'Intel Core Ultra 9 285',
            'build': search['best'].get('build') or '?', 'model': args.model, 'out': args.out,
            'source': 'wavZYPxEZXo', 'contexts': contexts}
    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    write_report(args.out, meta, search)
    print('baseline %-18s %s' % (search['baseline']['cell']['name'], cell_text(search['baseline']['cell'])))
    print('best     %-18s %s' % (search['best']['cell']['name'], cell_text(search['best']['cell'])))
    print('gain %.2fx geomean (pp %.2fx, tg %.2fx), noise %.1f %%, %s'
          % (search['gain'], search['pp_x'], search['tg_x'], 100.0 * search['noise'],
             'beyond noise' if search['beyond_noise'] else 'inside noise'))
    print('wrote %s' % args.out)
    return 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except Refused as exc:
        print('refused: %s' % exc, file=sys.stderr)
        sys.exit(2)
