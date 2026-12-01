# SPDX-License-Identifier: MIT
"""Compare a regenerated output with the shipped one under the declared policy.

usage: compare_results.py NEW SHIPPED json|text|text-tolerant

json:          JSON files. A top-level "environment" field (interpreter, platform or package versions), if present,
               is removed from both sides and never compared: it describes the machine, not the mathematics.
               The shipped outputs record no such field; the rule is stated so that the policy is explicit.
               Every other value must be equal (the certified outputs are integer and rational arithmetic).
text:          text logs and TSV files; every line must be equal, except lines that report the interpreter,
               platform or package versions (lines starting "python", "platform", "interpreter" or "environment"),
               which are dropped from both sides.
text-tolerant: as text, but decimal numbers on corresponding lines must agree to 1e-9 (math.isclose with
               rel_tol = abs_tol = 1e-9); all other characters must match. Used only for results/phase_figure.log,
               a ten-digit floating-point root printed by the figure script.
Exit 1 on any difference. No assert statements: the checks stay active under python -O.
"""
import json
import math
import re
import sys

TOL = 1e-9
ENV_PREFIXES = ('python', 'platform', 'interpreter', 'environment')
NUM = re.compile(r'-?\d+\.\d+(?:[eE][-+]?\d+)?')


def json_walk(a, b, path, bad):
    if isinstance(a, dict) and isinstance(b, dict):
        if sorted(a) != sorted(b):
            bad.append(f'{path}: keys differ')
            return
        for k in a:
            json_walk(a[k], b[k], f'{path}.{k}', bad)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            bad.append(f'{path}: lengths differ')
            return
        for i, (x, y) in enumerate(zip(a, b)):
            json_walk(x, y, f'{path}[{i}]', bad)
    elif type(a) is not type(b) or a != b:
        bad.append(f'{path}: {a!r} vs {b!r}')


def lines(path):
    return [l for l in open(path).read().splitlines() if not l.strip().lower().startswith(ENV_PREFIXES)]


def main():
    new, old, mode = sys.argv[1], sys.argv[2], sys.argv[3]
    bad = []
    if mode == 'json':
        a, b = json.load(open(new)), json.load(open(old))
        for d in (a, b):
            if isinstance(d, dict):
                d.pop('environment', None)
        json_walk(a, b, '$', bad)
    elif mode in ('text', 'text-tolerant'):
        a, b = lines(new), lines(old)
        if len(a) != len(b):
            bad.append(f'line counts differ: {len(a)} vs {len(b)}')
        for i, (x, y) in enumerate(zip(a, b)):
            if x == y:
                continue
            if mode == 'text-tolerant' and NUM.sub('#', x) == NUM.sub('#', y):
                nx, ny = [float(v) for v in NUM.findall(x)], [float(v) for v in NUM.findall(y)]
                if all(math.isclose(p, q, rel_tol=TOL, abs_tol=TOL) for p, q in zip(nx, ny)):
                    continue
            bad.append(f'line {i + 1}: {x!r} vs {y!r}')
    else:
        sys.exit('mode must be json, text or text-tolerant')
    if bad:
        print('FAIL', new, *bad[:20], sep='\n  ')
        sys.exit(1)
    print(f'match ({mode}; environment fields excluded): {new}')


if __name__ == '__main__':
    main()
