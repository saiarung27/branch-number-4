"""Driver: encode, run kissat with a time limit, decode and verify.

Usage:
  python3 src/search.py --n 8 --d 2 --k 4 --group trivial --zero --lex --timeout 3600
  python3 src/search.py --n 12 --d 2 --k 4 --group cyclic --timeout 1800

Writes cnf/<tag>.cnf and results/<tag>.json. A SAT answer is decoded and
re-checked with the independent checker (src/check.py) before it is recorded.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(__file__))
from encode import cyclic_group, decode, dihedral_group, encode  # noqa: E402
import check  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KISSAT = os.environ.get("KISSAT", "/home/claude/tools/kissat")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=0)
    ap.add_argument("--d", type=int, default=2)
    ap.add_argument("--k", type=int, default=4)
    ap.add_argument("--group", default="trivial")
    ap.add_argument("--zero", action="store_true")
    ap.add_argument("--lex", action="store_true")
    ap.add_argument("--lex-all", action="store_true", help="lex-leader for all transpositions")
    ap.add_argument("--maxdeg0", action="store_true", help="zero concept has maximum degree")
    ap.add_argument("--max-size", type=int, default=None)
    ap.add_argument("--timeout", type=int, default=600)
    ap.add_argument("--proof", action="store_true", help="write a DRAT proof (UNSAT certificate)")
    ap.add_argument("--lib", default=None, help="group from src/groups.py LIBRARY (sets n)")
    args = ap.parse_args()

    n = args.n
    group = None
    if args.lib:
        from encode import group_closure
        from groups import LIBRARY
        n, gens = LIBRARY[args.lib]
        group = gens  # encoder closes orbits under generators
        args.group = args.lib
    elif args.group == "cyclic":
        group = cyclic_group(n)
    elif args.group == "dihedral":
        group = dihedral_group(n)

    tag = f"n{n}_d{args.d}_k{args.k}_{args.group}" + ("_zero" if args.zero else "") + \
          ("_lex" if args.lex else "") + ("all" if args.lex_all else "") + ("_maxdeg0" if args.maxdeg0 else "") + (f"_max{args.max_size}" if args.max_size else "")
    t0 = time.time()
    cnf, cvar = encode(n, args.d, args.k, group=group, zero=args.zero, lex=args.lex,
                       max_size=args.max_size, lex_all=args.lex_all, maxdeg0=args.maxdeg0)
    t_enc = time.time() - t0
    os.makedirs(os.path.join(ROOT, "cnf"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "results"), exist_ok=True)
    cnf_path = os.path.join(ROOT, "cnf", tag + ".cnf")
    cnf.write(cnf_path, comments=[f"VC<={args.d}, TD_min>={args.k}, n={n}, group={args.group}, "
                                  f"zero={args.zero}, lex={args.lex}, max_size={args.max_size}"])
    print(f"[{tag}] vars={cnf.nvars} clauses={len(cnf.clauses)} encode={t_enc:.1f}s", flush=True)

    cmd = [KISSAT, "-q", f"--time={args.timeout}", cnf_path]
    if args.proof:
        cmd = [KISSAT, "-q", "--no-binary", f"--time={args.timeout}", cnf_path,
               os.path.join(ROOT, "cnf", tag + ".drat")]
    t1 = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True)
    t_solve = time.time() - t1
    status = "UNKNOWN"
    model = []
    for line in proc.stdout.splitlines():
        if line.startswith("s "):
            status = line[2:].strip()
        elif line.startswith("v "):
            model.extend(int(x) for x in line[2:].split())
    result = {
        "tag": tag, "n": n, "d": args.d, "k": args.k, "group": args.group,
        "zero": args.zero, "lex": args.lex, "max_size": args.max_size,
        "vars": cnf.nvars, "clauses": len(cnf.clauses),
        "solver": "kissat " + subprocess.run([KISSAT, "--version"], capture_output=True,
                                              text=True).stdout.strip(),
        "timeout_s": args.timeout, "solve_s": round(t_solve, 1), "status": status,
    }
    if status == "SATISFIABLE":
        concepts = decode(model, cvar)
        rep = check.report(concepts, n)
        result["class"] = ["".join(str((c >> i) & 1) for i in range(n)) for c in concepts]
        result["check"] = rep
        ok = rep["vc_dimension"] <= args.d and rep["td_min"] >= args.k
        result["verified"] = ok
    print(json.dumps({k: v for k, v in result.items() if k != "class"}, indent=1), flush=True)
    with open(os.path.join(ROOT, "results", tag + ".json"), "w") as f:
        json.dump(result, f, indent=1)
    if status != "UNSATISFIABLE" or not args.proof:
        pass
    # CNF files can be large; keep them out of git (see .gitignore).


if __name__ == "__main__":
    main()
