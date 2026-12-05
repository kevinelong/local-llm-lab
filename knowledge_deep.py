#!/usr/bin/env python3
"""knowledge_deep.py - run the deep knowledge instrument from the repository root.

The code lives in `instruments/knowledge-deep-mirror/`, which is the published copy of
`C:/Users/kevin/ai_bench/new-items-20261007/knowledge_deep.py` (a scratch tree that is not a git repository).
This file exists so the row's own acceptance - `python knowledge_deep.py --cap-selftest` - is a command that
can be typed from the repository root, and it is a *launcher* rather than a second copy: two copies of a
marking rule is how an instrument starts disagreeing with itself about which replies it counted.

It loads the mirror by path, so a stray `knowledge_deep` elsewhere on `sys.path` cannot be the one that runs.
`--cap-selftest` needs no engine, no corpus and no network; a live run needs `--url` and the pinned corpus.
"""
import importlib.util
import sys
from pathlib import Path

MIRROR = Path(__file__).resolve().parent / 'instruments' / 'knowledge-deep-mirror' / 'knowledge_deep.py'


def main():
    if not MIRROR.is_file():
        print('knowledge_deep: the mirrored instrument is missing: %s' % MIRROR, file=sys.stderr)
        return 2
    spec = importlib.util.spec_from_file_location('knowledge_deep_instrument', str(MIRROR))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.main()


if __name__ == '__main__':
    sys.exit(main())
