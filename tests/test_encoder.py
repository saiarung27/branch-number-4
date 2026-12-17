"""Exhaustive cross-check of the encoder against brute force on 4 points.

For every (d, k), the number of nonempty classes on 4 points with VC <= d and
TD_min >= k (brute force over all 2^16 classes, using src/check.py) must equal
the number of models of the CNF projected onto the concept variables (trivial
group, no symmetry breaking). With symmetry breaking (zero, lex, maxdeg0) the
CNF must be satisfiable exactly when such a class exists. Cyclic invariance is
checked the same way against brute force restricted to cyclic-invariant classes.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from pysat.solvers import Solver  # noqa: E402

import check  # noqa: E402
from encode import cyclic_group, encode, perm_concept  # noqa: E402

n = 4
N = 1 << n


def brute():
    stats = {}
    cyc = cyclic_group(n)
    for mask in range(1, 1 << N):
        concepts = [c for c in range(N) if (mask >> c) & 1]
        cls = check.as_tuples(concepts, n)
        vc = check.vc_dimension(cls, n)
        tdmin = min(check.teaching_dimension(c, cls, n) for c in cls)
        inv = all(((mask >> perm_concept(c, g)) & 1) for c in concepts for g in cyc)
        stats[mask] = (vc, tdmin, inv)
    return stats


def count_models(cnf, cvar):
    xs = sorted(set(cvar))
    cnt = 0
    with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
        while s.solve():
            m = set(l for l in s.get_model() if abs(l) in set(xs))
            cnt += 1
            s.add_clause([-l for l in m])
    return cnt


def sat(cnf):
    with Solver(name="cadical195", bootstrap_with=cnf.clauses) as s:
        return s.solve()


def main():
    stats = brute()
    bad = 0
    for d in range(0, 4):
        for k in range(0, 5):
            truth = sum(1 for (vc, td, _) in stats.values() if vc <= d and td >= k)
            truth_cyc = sum(1 for (vc, td, inv) in stats.values() if vc <= d and td >= k and inv)
            cnf, cvar = encode(n, d, k)
            got = count_models(cnf, cvar)
            cnf_c, cvar_c = encode(n, d, k, group=cyclic_group(n))
            # projected models count orbits-as-variables; invariant classes <-> assignments
            got_c = count_models(cnf_c, cvar_c)
            flags_ok = True
            if k >= 1:
                for kw in ({"zero": True}, {"zero": True, "lex": True},
                           {"zero": True, "lex": True, "maxdeg0": True},
                           {"zero": True, "lex": True, "lex_all": True}):
                    cnf_s, _ = encode(n, d, k, **kw)
                    flags_ok &= (sat(cnf_s) == (truth > 0))
            ok = (got == truth) and (got_c == truth_cyc) and flags_ok
            bad += not ok
            print(f"d={d} k={k}: brute={truth} cnf={got} | cyclic brute={truth_cyc} cnf={got_c} "
                  f"| symmetry-breaking consistent={flags_ok} {'OK' if ok else 'MISMATCH'}")
    print("ALL OK" if not bad else f"{bad} MISMATCHES")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
