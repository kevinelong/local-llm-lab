#!/usr/bin/env python3
"""ttft-latency-probe.py - client-side TTFT and inter-token latency p50 from SSE chunk arrival times.

Why this file exists: llama.cpp's response `timings` block (checked on b13418/b13515) exposes only
means (`prompt_ms`, `predicted_per_token_ms`) and no TTFT or latency percentile; docs/evidence/
expert-cache-hit-and-ttft.md records that a p50 needs a new run that timestamps SSE chunk arrival
at the client. This tool is that client-side probe.

Capture format (JSONL, one JSON object per line):
  {"t_ms": int, "event": "request"}                    the moment the request was sent
  {"t_ms": int, "event": "delta", "text": " tok"}      one streamed delta chunk's arrival
  {"t_ms": int, "event": "done"}                       end of stream
Optional "text" is ignored by the calculation.

Derived fields (the row's contract):
  ttft_ms     first delta t_ms minus the request's t_ms
  itl_p50_ms  median of consecutive delta t_ms gaps (even count -> mean of the two middle values)
  tokens      number of delta lines

Modes:
  --selftest             run the synthetic capture through the parser and check the expected values
  --replay CAPTURE       read a JSONL capture and print one JSON object with the three fields
  --live                 stream one request to an OpenAI-compatible server (llama-server), timestamp
                         SSE chunk arrival, write the capture and result JSON, and print the summary

No third-party imports: urllib/http.client only, so the tool runs on the lab's plain Python.
"""
import argparse
import http.client
import json
import os
import sys
import tempfile
import time
import urllib.parse

EVENTS = ('request', 'delta', 'done')


def median(values):
    s = sorted(values)
    n = len(s)
    if n == 0:
        return None
    if n % 2:
        return float(s[n // 2])
    return (s[n // 2 - 1] + s[n // 2]) / 2.0


def summarize_events(events):
    """Compute ttft_ms, itl_p50_ms and tokens from a list of capture events."""
    request_t = None
    deltas = []
    for i, ev in enumerate(events):
        if not isinstance(ev, dict):
            raise ValueError('line %d is not a JSON object' % (i + 1))
        kind = ev.get('event')
        if kind not in EVENTS:
            raise ValueError('line %d has unknown event %r' % (i + 1, kind))
        t = ev.get('t_ms')
        if not isinstance(t, (int, float)) or isinstance(t, bool):
            raise ValueError('line %d has non-numeric t_ms %r' % (i + 1, t))
        if kind == 'request':
            if request_t is None:
                request_t = t
        elif kind == 'delta':
            deltas.append(t)
    if request_t is None:
        raise ValueError('capture has no request event')
    if not deltas:
        raise ValueError('capture has no delta events')
    ttft_ms = deltas[0] - request_t
    itls = [deltas[i] - deltas[i - 1] for i in range(1, len(deltas))]
    out = {
        'ttft_ms': float(ttft_ms),
        'itl_p50_ms': median(itls),
        'tokens': len(deltas),
    }
    if itls:
        out['itl_mean_ms'] = sum(itls) / float(len(itls))
        out['itl_min_ms'] = float(min(itls))
        out['itl_max_ms'] = float(max(itls))
        out['itl_n'] = len(itls)
    else:
        out['itl_mean_ms'] = None
        out['itl_min_ms'] = None
        out['itl_max_ms'] = None
        out['itl_n'] = 0
    out['duration_ms'] = float(deltas[-1] - request_t)
    return out


def read_capture(path):
    events = []
    with open(path, 'r', encoding='utf-8') as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                events.append(json.loads(line))
            except ValueError as exc:
                raise ValueError('%s:%d not JSON (%s)' % (path, lineno, exc))
    return events


def replay(path):
    return summarize_events(read_capture(path))


def selftest():
    synthetic = [{'t_ms': 0, 'event': 'request'}]
    for i in range(5):
        synthetic.append({'t_ms': 120 + 10 * i, 'event': 'delta', 'text': ' tok%d' % i})
    synthetic.append({'t_ms': 170, 'event': 'done'})

    got = summarize_events(synthetic)
    if abs(got['ttft_ms'] - 120) > 1e-9:
        raise SystemExit('selftest: ttft_ms expected 120, got %r' % (got['ttft_ms'],))
    if abs(got['itl_p50_ms'] - 10) > 1e-9:
        raise SystemExit('selftest: itl_p50_ms expected 10, got %r' % (got['itl_p50_ms'],))
    if got['tokens'] != 5:
        raise SystemExit('selftest: tokens expected 5, got %r' % (got['tokens'],))

    # Replay of the same capture through a file must equal the in-memory summary.
    fd, path = tempfile.mkstemp(prefix='ttft-selftest-', suffix='.jsonl')
    try:
        with os.fdopen(fd, 'w', encoding='utf-8') as fh:
            for row in synthetic:
                fh.write(json.dumps(row) + '\n')
        replayed = replay(path)
    finally:
        try:
            os.remove(path)
        except OSError:
            pass
    for key in ('ttft_ms', 'itl_p50_ms', 'tokens'):
        if replayed[key] != got[key]:
            raise SystemExit('selftest: replay %s %r != %r' % (key, replayed[key], got[key]))

    # Even-count median: gaps 10 and 30 -> 20.
    ev = [
        {'t_ms': 5, 'event': 'request'},
        {'t_ms': 25, 'event': 'delta'},
        {'t_ms': 35, 'event': 'delta'},
        {'t_ms': 65, 'event': 'delta'},
        {'t_ms': 70, 'event': 'done'},
    ]
    even = summarize_events(ev)
    if abs(even['itl_p50_ms'] - 20) > 1e-9:
        raise SystemExit('selftest: even-count median expected 20, got %r' % (even['itl_p50_ms'],))
    if abs(even['ttft_ms'] - 20) > 1e-9 or even['tokens'] != 3:
        raise SystemExit('selftest: even-count case wrong: %r' % (even,))

    # Error paths: no request, no delta, bad event name.
    for bad, why in (
        ([{'t_ms': 0, 'event': 'delta'}], 'no request'),
        ([{'t_ms': 0, 'event': 'request'}], 'no delta'),
        ([{'t_ms': 0, 'event': 'request'}, {'t_ms': 1, 'event': 'bogus'}], 'bad event'),
    ):
        try:
            summarize_events(bad)
        except ValueError:
            pass
        else:
            raise SystemExit('selftest: expected ValueError for %s' % why)

    print(json.dumps(got, sort_keys=True))
    return 0


def _parse_host(url):
    parsed = urllib.parse.urlparse(url)
    if parsed.scheme not in ('http', 'https'):
        raise ValueError('url must be http(s): %r' % url)
    host = parsed.hostname or '127.0.0.1'
    port = parsed.port or (443 if parsed.scheme == 'https' else 80)
    path = parsed.path or '/'
    return parsed.scheme, host, port, path


def live(args):
    scheme, host, port, path = _parse_host(args.url)
    endpoint = path.rstrip('/') + '/v1/chat/completions'
    payload = {
        'model': args.model,
        'messages': [{'role': 'user', 'content': args.prompt}],
        'max_tokens': args.max_tokens,
        'temperature': args.temperature,
        'seed': args.seed,
        'stream': True,
    }
    if args.no_thinking:
        payload['chat_template_kwargs'] = {'enable_thinking': False}
    body = json.dumps(payload).encode('utf-8')
    headers = {'Content-Type': 'application/json', 'Accept': 'text/event-stream'}

    cls = http.client.HTTPSConnection if scheme == 'https' else http.client.HTTPConnection
    conn = cls(host, port, timeout=args.timeout)
    events = [{'t_ms': 0, 'event': 'request'}]
    usage = None
    finish_reason = None
    raw_text = []
    try:
        t0 = time.perf_counter()
        conn.request('POST', endpoint, body=body, headers=headers)
        resp = conn.getresponse()
        if resp.status != 200:
            detail = resp.read().decode('utf-8', 'replace')[:400]
            raise SystemExit('live: HTTP %d from %s%s: %s' % (resp.status, host, endpoint, detail))
        while True:
            line = resp.readline()
            if not line:
                break
            t_ms = int(round((time.perf_counter() - t0) * 1000.0))
            text_line = line.decode('utf-8', 'replace').strip()
            if not text_line.startswith('data:'):
                continue
            data = text_line[5:].strip()
            if data == '[DONE]':
                events.append({'t_ms': t_ms, 'event': 'done'})
                continue
            try:
                chunk = json.loads(data)
            except ValueError:
                continue
            if isinstance(chunk, dict) and chunk.get('usage'):
                usage = chunk['usage']
            choices = chunk.get('choices') if isinstance(chunk, dict) else None
            if not choices:
                continue
            choice = choices[0] or {}
            if choice.get('finish_reason'):
                finish_reason = choice['finish_reason']
            delta = choice.get('delta') or {}
            token = delta.get('content')
            if not token:
                token = delta.get('reasoning_content')
            if token:
                raw_text.append(token)
                events.append({'t_ms': t_ms, 'event': 'delta', 'text': token})
        if events[-1]['event'] != 'done':
            events.append({'t_ms': int(round((time.perf_counter() - t0) * 1000.0)),
                           'event': 'done'})
    finally:
        conn.close()

    if not any(e['event'] == 'delta' for e in events):
        raise SystemExit('live: no delta chunks received; check the model/prompt response')
    summary = summarize_events(events)

    if args.capture_out:
        os.makedirs(os.path.dirname(os.path.abspath(args.capture_out)), exist_ok=True)
        with open(args.capture_out, 'w', encoding='utf-8') as fh:
            for ev in events:
                fh.write(json.dumps(ev) + '\n')
    result = dict(summary)
    result.update({
        'url': args.url,
        'model': args.model,
        'prompt': args.prompt,
        'max_tokens': args.max_tokens,
        'temperature': args.temperature,
        'seed': args.seed,
        'no_thinking': bool(args.no_thinking),
        'finish_reason': finish_reason,
        'usage': usage,
        'capture': args.capture_out,
        'capture_events': len(events),
        'text_chars': len(''.join(raw_text)),
    })
    if args.replay_check:
        if not args.capture_out:
            raise SystemExit('live: --replay-check needs --capture-out')
        replayed = replay(args.capture_out)
        for key in ('ttft_ms', 'itl_p50_ms', 'tokens'):
            if replayed[key] != summary[key]:
                raise SystemExit('live: replay mismatch on %s: %r vs %r'
                                 % (key, replayed[key], summary[key]))
        result['replay_matches'] = True
    if args.out:
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, 'w', encoding='utf-8') as fh:
            json.dump(result, fh, indent=1, sort_keys=True)
            fh.write('\n')
    print(json.dumps(summary, sort_keys=True))
    return 0


def main(argv=None):
    ap = argparse.ArgumentParser(description='Client-side TTFT and ITL p50 probe from SSE arrival times')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--replay', metavar='CAPTURE')
    ap.add_argument('--live', action='store_true')
    ap.add_argument('--url', default='http://127.0.0.1:18090')
    ap.add_argument('--model', default='default')
    ap.add_argument('--prompt', default='List the integers from 1 to 50 separated by single spaces. '
                                        'Output only the numbers.')
    ap.add_argument('--max-tokens', type=int, default=64)
    ap.add_argument('--temperature', type=float, default=0.0)
    ap.add_argument('--seed', type=int, default=0)
    ap.add_argument('--timeout', type=float, default=600.0)
    ap.add_argument('--no-thinking', action='store_true')
    ap.add_argument('--capture-out')
    ap.add_argument('--out')
    ap.add_argument('--replay-check', action='store_true')
    args = ap.parse_args(argv)

    try:
        if args.selftest:
            return selftest()
        if args.replay:
            print(json.dumps(replay(args.replay), sort_keys=True))
            return 0
        if args.live:
            return live(args)
    except (ValueError, OSError) as exc:
        print('ttft-latency-probe: error: %s' % exc, file=sys.stderr)
        return 2
    ap.error('choose one of --selftest, --replay CAPTURE or --live')


if __name__ == '__main__':
    sys.exit(main())
