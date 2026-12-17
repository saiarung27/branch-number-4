"""Group-invariant version of explore/small_part.py: look for 'bad' VC-2 classes
(every nonempty 2-part shatters a pair) that are invariant under a permutation
group of the points. A hit would refute P(2); UNSAT only excludes invariant classes.

Usage: python3 explore/small_part_sym.py cyclic 9 16      (cyclic groups, n = 9..16)
       python3 explore/small_part_sym.py lib s5_pairs psl2_11 ...
"""

import itertools
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from encode import CNF, perm_concept, restrict, set_orbit_reps  # noqa: E402
from groups import LIBRARY, cyclic  # noqa: E402

KISSAT = os.environ.get("KISSAT", "/home/claude/tools/kissat")


def build(n, gens, k=2, d=2):
    cnf = CNF()
    N = 1 << n
    var = [0] * N
    for c in range(N):
        if var[c]:
            continue
        v = cnf.new()
        var[c] = v
        stack = [c]
        while stack:
            e = stack.pop()
            for g in gens:
                f = perm_concept(e, g)
                if not var[f]:
                    var[f] = v
                    stack.append(f)
    allv = sorted(set(var))
    # at least two concepts
    if len(allv) == 1:
        cnf.add([-allv[0]])
    else:
        cnf.add(allv)
        # not a single fixed concept: if only the orbit of size 1 is chosen, fine-tune below
    sizes = {}
    for c in range(N):
        sizes[var[c]] = sizes.get(var[c], 0) + 1
    singles = [v for v in allv if sizes[v] == 1]
    # forbid classes consisting of exactly one concept (a single fixed point orbit)
    for v in singles:
        cnf.add([-v] + [u for u in allv if u != v])
    for S in (set_orbit_reps(n, d + 1, gens) if d is not None else []):
        zs = [cnf.new() for _ in range(1 << (d + 1))]
        cnf.add(zs)
        for c in range(N):
            cnf.add([-zs[restrict(c, S)], -var[c]])
    for Y in set_orbit_reps(n, k, gens):
        rest = [p for p in range(n) if p not in Y]
        for b in range(1 << k):
            members = [c for c in range(N) if restrict(c, Y) == b]
            svars = []
            for Z in itertools.combinations(rest, 2):
                s = cnf.new()
                svars.append(s)
                for q in range(4):
                    cnf.add([-s] + sorted({var[c] for c in members if restrict(c, Z) == q}))
            for v in sorted({var[c] for c in members}):
                cnf.add([-v] + svars)
    return cnf, var


def run(name, n, gens, timeout=900):
    cnf, var = build(n, gens)
    path = f"/tmp/sp_sym_{name}.cnf"
    cnf.write(path)
    out = subprocess.run([KISSAT, "-q", f"--time={timeout}", path], capture_output=True, text=True).stdout
    st = [l[2:] for l in out.splitlines() if l.startswith("s ")]
    model = set()
    for l in out.splitlines():
        if l.startswith("v "):
            model.update(int(t) for t in l[2:].split())
    cls = [c for c in range(1 << n) if var[c] in model]
    return (st[0] if st else "UNKNOWN"), cls


if __name__ == "__main__":
    jobs = []
    if sys.argv[1] == "cyclic":
        for n in range(int(sys.argv[2]), int(sys.argv[3]) + 1):
            jobs.append((f"cyclic{n}", n, cyclic(n)))
    else:
        for name in sys.argv[2:]:
            n, gens = LIBRARY[name]
            jobs.append((name, n, gens))
    for name, n, gens in jobs:
        st, cls = run(name, n, gens)
        print(f"{name} (n={n}): {st}" + (f" |C|={len(cls)}" if cls else ""), flush=True)
        if cls:
            print("   ", ["".join(str((c >> i) & 1) for i in range(n)) for c in cls], flush=True)
