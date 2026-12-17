"""Exploration: a route to upper bounds via 'small parts'.

For a k-set Y of points and a pattern b on Y, the part C^Y_b is the set of concepts
of C that read b on Y. If some nonempty part has VCD <= 1, then (Kuhlmann: a class
of VCD <= 1 has a concept with a teaching set of size <= 1) some concept of C has
a teaching set Y + {one point}, so TD_min(C) <= k + 1; applying this to every
subclass gives RTD(C) <= k + 1.

Chen-Cheng-Tang prove that for VCD 2 such a part exists with k = 5 (=> RTD <= 6).

P(k): every class with VCD <= 2 on n >= k points and at least two concepts has a
nonempty part C^Y_b (|Y| = k) of VCD <= 1.

This script searches for counterexamples to P(k): classes with VCD <= 2 in which
every nonempty part over every k-set shatters some 2-set outside Y.
"""

import itertools
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from encode import CNF, perm_concept, restrict  # noqa: E402

KISSAT = os.environ.get("KISSAT", "/home/claude/tools/kissat")


def build(n, k, d=2):
    cnf = CNF()
    N = 1 << n
    x = [cnf.new() for _ in range(N)]
    # VC <= 2
    for S in (itertools.combinations(range(n), d + 1) if d is not None else []):
        zs = [cnf.new() for _ in range(1 << (d + 1))]
        cnf.add(zs)
        for c in range(N):
            cnf.add([-zs[restrict(c, S)], -x[c]])
    # at least two concepts; WLOG 0 in C
    cnf.add([x[0]])
    cnf.add(x[1:])
    # every nonempty k-part shatters a 2-set outside Y
    for Y in itertools.combinations(range(n), k):
        rest = [p for p in range(n) if p not in Y]
        for b in range(1 << k):
            members = [c for c in range(N) if restrict(c, Y) == b]
            svars = []
            for Z in itertools.combinations(rest, 2):
                s = cnf.new()
                svars.append(s)
                for q in range(4):
                    cnf.add([-s] + [x[c] for c in members if restrict(c, Z) == q])
            for c in members:
                cnf.add([-x[c]] + svars)
    # lex-leader for adjacent transpositions (sound: the property and "0 in C" are
    # invariant under point permutations, which fix the zero concept)
    for i in range(n - 1):
        perm = list(range(n))
        perm[i], perm[i + 1] = perm[i + 1], perm[i]
        pairs = [(x[c], x[perm_concept(c, tuple(perm))]) for c in range(N)]
        pairs = [(a, b2) for a, b2 in pairs if a != b2]
        e_prev = None
        for j, (a, b2) in enumerate(pairs):
            base = [] if e_prev is None else [-e_prev]
            cnf.add(base + [a, -b2])
            if j < len(pairs) - 1:
                e = cnf.new()
                cnf.add(base + [-a, -b2, e])
                cnf.add(base + [a, b2, e])
                e_prev = e
    return cnf, x


def run(n, k, timeout=int(os.environ.get("TIMEOUT", "600"))):
    cnf, x = build(n, k)
    path = f"/tmp/small_part_n{n}_k{k}.cnf"
    cnf.write(path)
    out = subprocess.run([KISSAT, "-q", f"--time={timeout}", path], capture_output=True, text=True).stdout
    st = [l for l in out.splitlines() if l.startswith("s ")]
    model = set()
    for l in out.splitlines():
        if l.startswith("v "):
            model.update(int(t) for t in l[2:].split())
    cls = [c for c in range(1 << n) if x[c] in model]
    return (st[0][2:] if st else "UNKNOWN"), cls


if __name__ == "__main__":
    k = int(sys.argv[1])
    n0 = int(sys.argv[3]) if len(sys.argv) > 3 else k + 2
    for n in range(n0, int(sys.argv[2]) + 1):
        st, cls = run(n, k)
        print(f"k={k} n={n}: {st}" + (f"  |C|={len(cls)}" if cls else ""), flush=True)
        if cls:
            print("   ", ["".join(str((c >> i) & 1) for i in range(n)) for c in cls])
            break
