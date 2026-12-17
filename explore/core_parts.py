"""Which part-size constraints does the L(2) contradiction actually use?

Builds the L(2) instance of explore/minsize_part.py on n points with one selector
literal per 'other 2-part (Y', b')' minimality constraint, solves under assumptions
with CaDiCaL (pysat), and shrinks the unsatisfiable core by deletion. Prints the
parts in a minimal core, relative to P = C^{0,1}_{00} shattering Z = {2,3}.
"""

import itertools
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from encode import CNF, restrict  # noqa: E402
from pysat.card import ITotalizer  # noqa: E402
from pysat.solvers import Solver  # noqa: E402


def build(n, k=2):
    cnf = CNF()
    N = 1 << n
    x = [cnf.new() for _ in range(N)]
    for S in itertools.combinations(range(n), 3):
        zs = [cnf.new() for _ in range(8)]
        cnf.add(zs)
        for c in range(N):
            cnf.add([-zs[restrict(c, S)], -x[c]])
    Y, Z = tuple(range(k)), (k, k + 1)
    P = [c for c in range(N) if restrict(c, Y) == 0]
    cnf.add([x[0]])
    for q in range(4):
        cnf.add([x[c] for c in P if restrict(c, Z) == q])
    m = n - k
    ub = min(len(P), 1 + m + m * (m - 1) // 2)
    top = cnf.nvars
    totP = ITotalizer(lits=[x[c] for c in P], ubound=ub, top_id=top)
    cnf.clauses.extend(totP.cnf.clauses)
    top = max(top, totP.top_id)
    if ub < len(P):
        cnf.add([-totP.rhs[ub]])
    sel = {}
    for Yp in itertools.combinations(range(n), k):
        for bp in range(1 << k):
            if Yp == Y and bp == 0:
                continue
            M = [c for c in range(N) if restrict(c, Yp) == bp]
            top += 1
            s = top
            sel[s] = (Yp, bp)
            top += 1
            nonempty = top
            for c in M:
                cnf.add([-x[c], nonempty])
            negM = ITotalizer(lits=[-x[c] for c in M], ubound=len(M), top_id=top)
            cnf.clauses.extend(negM.cnf.clauses)
            top = max(top, negM.top_id)
            for t in range(1, ub + 1):
                j = len(M) - t
                if j < 0:
                    continue
                cnf.add([-s, -totP.rhs[t - 1], -nonempty, -negM.rhs[j]])
    cnf.nvars = max(cnf.nvars, top)
    return cnf, sel


def minimal_core(n):
    cnf, sel = build(n)
    with Solver(name="cadical195", bootstrap_with=cnf.clauses) as S:
        assumps = sorted(sel)
        assert not S.solve(assumptions=assumps)
        core = sorted(S.get_core())
        i = 0
        while i < len(core):
            trial = core[:i] + core[i + 1:]
            if not S.solve(assumptions=trial):
                core = sorted(S.get_core())
                core = [c for c in core if c in set(trial)]
            else:
                i += 1
        return [sel[s] for s in core]


if __name__ == "__main__":
    n = int(sys.argv[1])
    names = {0: "y1", 1: "y2", 2: "z1", 3: "z2"}
    core = minimal_core(n)
    print(f"n={n}: minimal core uses {len(core)} part constraints")
    for Yp, bp in core:
        lab = [names.get(p, f"w{p - 3}") for p in Yp]
        print(f"  pair {lab} pattern {bp & 1}{(bp >> 1) & 1}")
