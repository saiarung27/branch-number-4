"""Independent checks in plain Python 3 (no Lean, no extra modules).

Reads the data tables straight from the Lean sources, so the numbers checked
here are the numbers the proof uses."""
import itertools, re, sys
from pathlib import Path

root = Path(__file__).resolve().parent.parent
def table(path, name):
    src = (root / path).read_text()
    body = re.search(rf"def {name}\s*:\s*List Nat\s*:=\s*\[([^\]]*)\]", src).group(1)
    return [int(t) for t in body.replace("\n", " ").split(",")]

rows = table("Branch/Hadamard.lean", "rows")
codewords = table("Branch/Hadamard.lean", "codewords")
entries = table("Branch/Witness.lean", "entries")
d = lambda a, b: bin(a ^ b).count("1")
ok = True
def check(cond, msg):
    global ok
    print(("PASS " if cond else "FAIL ") + msg)
    ok &= bool(cond)

# Hadamard structure
check(len(rows) == 20 and all(r < 2**19 for r in rows), "20 rows of length 19")
check(all(d(a, b) == 10 for a, b in itertools.combinations(rows, 2)), "rows pairwise at distance 10")
H = [[1] + [1 - 2 * ((r >> j) & 1) for j in range(19)] for r in rows]
check(all(sum(x * y for x, y in zip(H[i], H[k])) == (20 if i == k else 0)
          for i in range(20) for k in range(20)), "restored 20x20 matrix satisfies H H^T = 20 I")
check([w % 16 for w in codewords] == list(range(16)), "codewords are systematic on the four low bits")
check(sum(w not in rows for w in codewords) == 1 and codewords[4] == 71188 and 71188 not in rows,
      "exactly one codeword (71188, input 4) is not a row")

def dbn(table_, m):
    mask = (1 << m) - 1
    return min(d(x, y) + d(table_[x] & mask, table_[y] & mask)
               for x, y in itertools.combinations(range(16), 2))
hent = [w >> 4 for w in codewords]
for name, t in (("Hadamard construction", hent), ("second witness", entries)):
    check(dbn(t, 15) == 10, f"{name}: DBN of 4 -> 15 bits is 10")
    check(dbn(t, 14) == 9, f"{name}: DBN of 4 -> 14 bits is 9")

# Counting bound and lengths
plotkin = lambda n: max(r for r in range(40) if 240 * r <= 128 * (4 + n))
check(plotkin(14) == 9 and plotkin(15) == 10, "Plotkin: r <= 9 at n = 14 and r <= 10 at n = 15")
check(240 * 10 > 128 * (4 + 14), "no distance-10 code of length 18, hence none of distance 9 at length 17")
griesmer = lambda k, dd: sum(-(-dd // 2**i) for i in range(k))
check(griesmer(4, 9) == 19 and griesmer(4, 10) == 20, "Griesmer bound: 19 for d = 9, 20 for d = 10")

# The two constructions are inequivalent (different distance distributions)
dist = lambda ws: sorted(d(a, b) for a, b in itertools.combinations(ws, 2))
gpt = [x | (e << 4) for x, e in enumerate(entries)]
check(dist(codewords) != dist(gpt), "the two codes have different distance distributions")

# Negative controls: a damaged table must fail
bad = list(hent); bad[4] ^= 1 << 6
check(dbn(bad, 15) < 10, "control: flipping one output bit of the extra word breaks distance 10")
bad = list(entries); bad[1] = 0
check(dbn(bad, 14) < 9, "control: damaging the second witness breaks distance 9")
print("ALL PYTHON CHECKS PASSED" if ok else "PYTHON CHECKS FAILED")
sys.exit(0 if ok else 1)
