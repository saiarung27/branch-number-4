"""Weighted local relaxation of L(2) on s points.

L(2): in a class C with VCD(C) <= 2, a nonempty 2-part of minimum size has VCD <= 1.

Suppose L(2) fails for C on n >= s points: P = C^Y_b is a minimum-size nonempty
2-part shattering a pair Z. Project C onto any s points S containing Y and Z and
let w_p = number of concepts of C whose restriction to S is p. Then
  * the support {p : w_p > 0} has VC dimension <= 2 on S;
  * for every pair Y' in S and pattern b', the weight of the part p|Y' = b' is 0
    or at least m = weight of P (it is exactly the size of the 2-part C^{Y'}_{b'});
  * P's weight is spread over all four patterns of Z.
So if this system has no real solution for some s, L(2) holds for every class
(classes on fewer points are padded with constant points), hence P(2), hence
RTD <= 3 for VCD-2 classes.

Result (Dec 2026): feasible for s = 4, 5, 6, and a feasible configuration
extends to s+1 by a constant point, so this relaxation is feasible for every s and
cannot prove L(2) on its own.

Usage: python3 explore/weighted_local.py 4 7
"""

import itertools
import sys
import time

import z3


def system(s):
    pts = range(s)
    pats = list(itertools.product((0, 1), repeat=s))
    w = {p: z3.Real("w_" + "".join(map(str, p))) for p in pats}
    sol = z3.Solver()
    for p in pats:
        sol.add(w[p] >= 0)
    Y, Z = (0, 1), (2, 3)
    P = [p for p in pats if p[0] == 0 and p[1] == 0]
    m = z3.Sum([w[p] for p in P])
    for q in itertools.product((0, 1), repeat=2):
        sol.add(z3.Sum([w[p] for p in P if (p[2], p[3]) == q]) >= 1)
    for T in itertools.combinations(pts, 3):
        alts = []
        for r in itertools.product((0, 1), repeat=3):
            alts.append(z3.And([w[p] == 0 for p in pats if tuple(p[t] for t in T) == r]))
        sol.add(z3.Or(alts))
    for Yp in itertools.combinations(pts, 2):
        for bp in itertools.product((0, 1), repeat=2):
            if Yp == Y and bp == (0, 0):
                continue
            part = z3.Sum([w[p] for p in pats if (p[Yp[0]], p[Yp[1]]) == bp])
            sol.add(z3.Or(part == 0, part >= m))
    return sol, w, pats


if __name__ == "__main__":
    lo, hi = int(sys.argv[1]), int(sys.argv[2])
    for s in range(lo, hi + 1):
        t = time.time()
        sol, w, pats = system(s)
        r = sol.check()
        print(f"s={s}: {r} ({time.time() - t:.1f}s)", flush=True)
        if r == z3.sat:
            mdl = sol.model()
            sup = {}
            for p in pats:
                v = mdl.eval(w[p], model_completion=True)
                if not z3.is_rational_value(v) or v.as_fraction() != 0:
                    sup["".join(map(str, p))] = str(v)
            print("   support:", sup, flush=True)
