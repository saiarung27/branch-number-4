"""Exploration: must an inclusion-minimal nonempty k-part (default k = 2) of a VC-2 class have VCD <= 1?

(For VCD-1 classes the analogous statement for 1-parts is how Kuhlmann's
TD_min <= 1 is proved; Chen-Cheng-Tang use the same idea with 5-parts.)

Search for a class C on n points with VCD(C) <= 2 in which P = C^{{0,1}}_{00} is
nonempty, shatters {2,3}, and no other nonempty 2-part is a proper subset of P.
WLOG (point permutations and XOR with a concept of P) these choices are fixed and
the zero concept lies in P.
"""

import itertools
import os
import subprocess
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from encode import CNF, restrict  # noqa: E402

KISSAT = os.environ.get("KISSAT", "/home/claude/tools/kissat")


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
    inP = set(P)
    cnf.add([x[0]])
    for q in range(4):
        cnf.add([x[c] for c in P if restrict(c, Z) == q])
    for Yp in itertools.combinations(range(n), k):
        for bp in range(1 << k):
            if Yp == Y and bp == 0:
                continue
            M = [c for c in range(N) if restrict(c, Yp) == bp]
            Mset = set(M)
            outside = [c for c in M if c not in inP]
            missing = [c for c in P if c not in Mset]
            a = cnf.new()
            cnf.add([-a] + [x[c] for c in outside])
            f = cnf.new()
            for c in missing:
                cnf.add([-f, -x[c]])
            for c in M:
                if c in inP:
                    cnf.add([-x[c], a, f])
    return cnf, x


if __name__ == "__main__":
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 2
    for n in range(k + 2, int(sys.argv[1]) + 1):
        cnf, x = build(n, k)
        path = f"/tmp/minimal_part_n{n}_k{k}.cnf"
        cnf.write(path)
        out = subprocess.run([KISSAT, "-q", "--time=900", path], capture_output=True, text=True).stdout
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
