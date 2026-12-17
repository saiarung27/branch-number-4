"""Independent brute-force checker for concept classes.

Shares no code with the encoder. A class is a list of concepts, each a tuple of
0/1 labels on points 0..n-1 (or an n-bit integer, converted on load).

Computes: VC dimension, teaching dimension of every concept, TD_min and the
recursive teaching dimension (RTD) by the standard peeling procedure
(repeatedly remove all concepts of minimum teaching dimension in the remaining
class; RTD is the largest minimum seen).
"""

from __future__ import annotations

import itertools
import json
import sys


def as_tuples(concepts, n):
    out = []
    for c in concepts:
        if isinstance(c, int):
            out.append(tuple((c >> i) & 1 for i in range(n)))
        elif isinstance(c, str):
            out.append(tuple(int(ch) for ch in c))
        else:
            out.append(tuple(c))
    return out


def shattered(cls, pts):
    patterns = {tuple(c[p] for p in pts) for c in cls}
    return len(patterns) == 2 ** len(pts)


def vc_dimension(cls, n):
    if not cls:
        return -1
    d = 0
    for size in range(1, n + 1):
        if any(shattered(cls, pts) for pts in itertools.combinations(range(n), size)):
            d = size
        else:
            break
    return d


def teaching_dimension(c, cls, n):
    others = [o for o in cls if o != c]
    for size in range(0, n + 1):
        for pts in itertools.combinations(range(n), size):
            if all(any(o[p] != c[p] for p in pts) for o in others):
                return size
    return n  # unreachable for distinct concepts


def rtd(cls, n):
    remaining = list(dict.fromkeys(cls))
    best = 0
    layers = []
    while remaining:
        tds = {c: teaching_dimension(c, remaining, n) for c in remaining}
        m = min(tds.values())
        best = max(best, m)
        layer = [c for c in remaining if tds[c] == m]
        layers.append((m, len(layer)))
        remaining = [c for c in remaining if tds[c] != m]
    return best, layers


def report(concepts, n):
    cls = list(dict.fromkeys(as_tuples(concepts, n)))
    tds = [teaching_dimension(c, cls, n) for c in cls]
    r, layers = rtd(cls, n)
    return {
        "n": n,
        "size": len(cls),
        "vc_dimension": vc_dimension(cls, n),
        "td_min": min(tds) if tds else None,
        "td_max": max(tds) if tds else None,
        "rtd": r,
        "rtd_layers": layers,
    }


if __name__ == "__main__":
    data = json.load(open(sys.argv[1]))
    print(json.dumps(report(data["concepts"], data["n"]), indent=2))
