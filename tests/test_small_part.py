"""Controls for the P(2) searches (explore/small_part*.py) on 4 points, where brute force
shows the only 'bad' class (every nonempty 2-part shatters a pair) is the full cube
{0,1}^4, which has VC dimension 4."""
import os, subprocess, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "explore"))
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
import small_part, small_part_sym
from groups import cyclic
K = os.environ.get("KISSAT", "/home/claude/tools/kissat")
def solve(cnf):
    cnf.write("/tmp/ctl.cnf")
    out = subprocess.run([K, "-q", "/tmp/ctl.cnf"], capture_output=True, text=True).stdout
    return [l[2:] for l in out.splitlines() if l.startswith("s ")][0]
ok = True
for d, want in ((None, "SATISFIABLE"), (4, "SATISFIABLE"), (3, "UNSATISFIABLE"), (2, "UNSATISFIABLE")):
    a = solve(small_part.build(4, 2, d=d)[0]); b = solve(small_part_sym.build(4, cyclic(4), d=d)[0])
    print(f"d={d}: plain={a} cyclic={b} expected={want}")
    ok &= (a == want == b)
print("ALL OK" if ok else "MISMATCH"); sys.exit(0 if ok else 1)
