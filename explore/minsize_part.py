"""Exploration: must a minimum-SIZE nonempty k-part of a VC-2 class have VCD <= 1?

Search for a class C (VCD <= 2) in which P = C^{{0..k-1}}_{0..0} is nonempty,
shatters {k, k+1}, contains the zero concept, and every other nonempty k-part has
at least |P| concepts. (Inclusion-minimal parts can shatter pairs for k <= 4, see
minimal_part.py; this asks the same for the cardinality-minimal choice.)
"""

import itertools
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from encode import CNF, restrict  # noqa: E402
from pysat.card import ITotalizer  # noqa: E402

KISSAT = os.environ.get("KISSAT", "/home/claude/tools/kissat")


def build(n, k=2, vc=True, disjoint_only=False):
    cnf = CNF()
    N = 1 << n
    x = [cnf.new() for _ in range(N)]
    for S in (itertools.combinations(range(n), 3) if vc else []):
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
    ub = min(len(P), 1 + m + m * (m - 1) // 2)  # Sauer-Shelah bound on |P|
    top = cnf.nvars
    totP = ITotalizer(lits=[x[c] for c in P], ubound=ub, top_id=top)
    cnf.clauses.extend(totP.cnf.clauses)
    top = max(top, totP.top_id)
    # |P| <= ub (redundant but keeps counters small)
    if ub < len(P):
        cnf.add([-totP.rhs[ub]])
    for Yp in itertools.combinations(range(n), k):
        for bp in range(1 << k):
            if Yp == Y and bp == 0:
                continue
            if disjoint_only and set(Yp) & set(Y):
                continue
            M = [c for c in range(N) if restrict(c, Yp) == bp]
            nonempty = cnf.nvars = max(cnf.nvars, top) + 1
            top = nonempty
            for c in M:
                cnf.add([-x[c], nonempty])
            # count_M >= t for t = 1..ub whenever count_P >= t and M nonempty;
            # "count_M <= t-1" is forced true by a totalizer over the negated literals.
            negM = ITotalizer(lits=[-x[c] for c in M], ubound=len(M), top_id=top)
            cnf.clauses.extend(negM.cnf.clauses)
            top = max(top, negM.top_id)
            for t in range(1, ub + 1):
                j = len(M) - t  # #false >= len(M)-t+1  <=>  count_M <= t-1
                if j < 0:
                    continue
                cnf.add([-totP.rhs[t - 1], -nonempty, -negM.rhs[j]])
    cnf.nvars = max(cnf.nvars, top)
    return cnf, x


if __name__ == "__main__":
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    n0 = int(sys.argv[3]) if len(sys.argv) > 3 else k + 2
    for n in range(n0, int(sys.argv[1]) + 1):
        dis = os.environ.get("DISJOINT_ONLY") == "1"
        cnf, x = build(n, k, disjoint_only=dis)
        path = f"/tmp/minsize_part_n{n}_k{k}{'_dis' if dis else ''}.cnf"
        cnf.write(path)
        out = subprocess.run([KISSAT, "-q", "--time=" + os.environ.get("TIMEOUT", "900") + "", path], capture_output=True, text=True).stdout
        st = [l[2:] for l in out.splitlines() if l.startswith("s ")]
        model = set()
        for l in out.splitlines():
            if l.startswith("v "):
                model.update(int(t) for t in l[2:].split())
        cls = [c for c in range(1 << n) if x[c] in model]
        print(f"k={k} n={n}: {st[0] if st else 'UNKNOWN'}" + (f" |C|={len(cls)}" if cls else ""), flush=True)
        if cls:
            print("   ", ["".join(str((c >> i) & 1) for i in range(n)) for c in cls], flush=True)
            break
