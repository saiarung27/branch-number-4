"""Exploration: does a strengthened statement hold that would give RTD <= 3 for VC-2
classes by induction on the number of points?

Claim S(n): for every class A on n points with VCD(A) <= 2 and every subclass
D of A with VCD(D) <= 1 and D != A, some concept a in A \\ D has TD(a, A) <= 3.

Why it would suffice: for a VC-2 class C on n+1 points and a point x, let
A = C restricted to the other n points and D = the concepts of A with both
extensions in C (VCD(D) <= 1). If D = A then C = A x {0,1} with VCD(A) <= 1, so
some concept has TD <= 1 + 1. Otherwise S(n) gives a in A \\ D with a teaching set
T of size <= 3 in A; a has a unique extension in C, which T then teaches in C.

This script asks a SAT solver for a counterexample to S(n) (A, D such that every
a in A \\ D has TD(a, A) >= 4).
"""

import itertools
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from encode import CNF, restrict  # noqa: E402

KISSAT = os.environ.get("KISSAT", "/home/claude/tools/kissat")


def build(n, k=4):
    cnf = CNF()
    N = 1 << n
    x = [cnf.new() for _ in range(N)]  # c in A
    y = [cnf.new() for _ in range(N)]  # c in D
    for c in range(N):
        cnf.add([-y[c], x[c]])
    # some concept in A \ D
    u = [cnf.new() for _ in range(N)]
    for c in range(N):
        cnf.add([-u[c], x[c]])
        cnf.add([-u[c], -y[c]])
        cnf.add([u[c], -x[c], y[c]])
    cnf.add(u)
    # VC(A) <= 2
    for S in itertools.combinations(range(n), 3):
        zs = [cnf.new() for _ in range(8)]
        cnf.add(zs)
        for c in range(N):
            cnf.add([-zs[restrict(c, S)], -x[c]])
    # VC(D) <= 1
    for S in itertools.combinations(range(n), 2):
        zs = [cnf.new() for _ in range(4)]
        cnf.add(zs)
        for c in range(N):
            cnf.add([-zs[restrict(c, S)], -y[c]])
    # every a in A \ D has TD(a, A) >= k
    for T in itertools.combinations(range(n), k - 1):
        buckets = [[] for _ in range(1 << (k - 1))]
        for c in range(N):
            buckets[restrict(c, T)].append(x[c])
        ws = []
        for lits in buckets:
            w = cnf.new()
            ws.append(w)
            s_prev, ts = None, []
            for i, lit in enumerate(lits):
                if i > 0:
                    t = cnf.new()
                    cnf.add([-t, lit])
                    cnf.add([-t, s_prev])
                    ts.append(t)
                if i < len(lits) - 1:
                    s = cnf.new()
                    cnf.add([-s, lit] if s_prev is None else [-s, s_prev, lit])
                    s_prev = s
            cnf.add([-w] + ts)
        for c in range(N):
            cnf.add([-u[c], ws[restrict(c, T)]])
    # symmetry breaking: 0 in A \ D (XOR by a fixed concept preserves everything)
    cnf.add([u[0]])
    return cnf, x, y


def main():
    for n in range(4, int(sys.argv[1]) + 1 if len(sys.argv) > 1 else 8):
        cnf, x, y = build(n)
        path = f"/tmp/strong_claim_n{n}.cnf"
        cnf.write(path)
        out = subprocess.run([KISSAT, "-q", "--time=1800", path], capture_output=True, text=True).stdout
        status = [l for l in out.splitlines() if l.startswith("s ")]
        print(n, status[0] if status else "UNKNOWN", flush=True)
        if status and "UNSAT" not in status[0]:
            model = set()
            for l in out.splitlines():
                if l.startswith("v "):
                    model.update(int(t) for t in l[2:].split())
            A = [c for c in range(1 << n) if x[c] in model]
            D = [c for c in range(1 << n) if y[c] in model]
            fmt = lambda c: "".join(str((c >> i) & 1) for i in range(n))
            print("  A =", [fmt(c) for c in A])
            print("  D =", [fmt(c) for c in D])
            break


if __name__ == "__main__":
    main()
