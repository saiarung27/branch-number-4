"""Cube-and-conquer split of the unrestricted search by the degree of the zero concept.

With `zero`, `lex_all` (lex-leader for every transposition, variable order =
concept integer value) the weight-1 concepts in C form a prefix e_0, ..., e_{t-1}
(for i < j the first position where a class and its (i j)-swap can differ is
concept e_i, so lex-maximality forces x[e_i] >= x[e_j]). Hence t = deg(0) in the
one-inclusion graph and the cubes
    cube_t :  x[e_0] = ... = x[e_{t-1}] = 1,  x[e_t] = 0      (t = 0..n)
partition the search space. `maxdeg0` additionally makes deg(0) the maximum degree.

Usage: python3 src/cubes.py --n 9 --k 4   (writes cnf/cubes_n9_k4/cube_t.cnf)
"""

import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from encode import encode  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, required=True)
    ap.add_argument("--d", type=int, default=2)
    ap.add_argument("--k", type=int, default=4)
    args = ap.parse_args()
    n = args.n
    cnf, cvar = encode(n, args.d, args.k, zero=True, lex=True, lex_all=True, maxdeg0=True)
    out = os.path.join(ROOT, "cnf", f"cubes_n{n}_d{args.d}_k{args.k}")
    os.makedirs(out, exist_ok=True)
    base = cnf.clauses
    for t in range(n + 1):
        units = [[cvar[1 << i]] for i in range(t)]
        if t < n:
            units.append([-cvar[1 << t]])
        cnf.clauses = base + units
        cnf.write(os.path.join(out, f"cube_{t}.cnf"),
                  comments=[f"n={n} d={args.d} k={args.k} zero lex_all maxdeg0; cube deg(0)={t}"])
    print(out, cnf.nvars, len(base))


if __name__ == "__main__":
    main()
