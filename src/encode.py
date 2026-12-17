"""CNF encoding: concept classes on n points with VC dimension <= d in which
every concept has teaching dimension >= k.

Concepts are n-bit integers (bit i = label of point i). A class C is chosen by
one Boolean variable per concept (or per orbit of concepts when the class is
required to be invariant under a permutation group G of the points).

Constraints
  VC <= d   : for every (d+1)-set S of points, some pattern on S is realised by
              no concept of C.
  TD >= k   : for every concept c in C and every (k-1)-set T of points, some
              other concept c' in C agrees with c on T (so no set of size <= k-1
              teaches c; subsets of a non-teaching set are non-teaching).
  nonempty  : C is not empty.

Because RTD(C) = max over subclasses C' of TD_min(C') (Doliwa et al., JMLR 2014)
and VC dimension is monotone, a satisfying class with d = 2, k = 4 certifies that
some class of VC dimension 2 has RTD >= 4. Unsatisfiability for (n, d, k) with
trivial G shows that no class on n points has VCD <= d and RTD >= k.

Symmetry breaking (only used with trivial G, and only if requested):
  zero      : the all-zero concept is in C (sound: XOR-ing every concept with a
              fixed mask preserves VC dimension and all teaching dimensions).
  lex       : lex-leader constraints for the adjacent transpositions of points
              (sound: the solution set with 0 in C is closed under point
              permutations, which fix the zero concept).
"""

from __future__ import annotations

import itertools
from dataclasses import dataclass, field


def perm_concept(c: int, perm: tuple[int, ...]) -> int:
    """Image of concept c under the point permutation perm (point i -> perm[i])."""
    out = 0
    i = 0
    while c:
        if c & 1:
            out |= 1 << perm[i]
        c >>= 1
        i += 1
    return out


def group_closure(gens: list[tuple[int, ...]], n: int) -> list[tuple[int, ...]]:
    ident = tuple(range(n))
    elems = {ident}
    frontier = [ident]
    while frontier:
        new = []
        for g in frontier:
            for h in gens:
                gh = tuple(h[g[i]] for i in range(n))
                if gh not in elems:
                    elems.add(gh)
                    new.append(gh)
        frontier = new
    return sorted(elems)


def cyclic_group(n: int) -> list[tuple[int, ...]]:
    return group_closure([tuple((i + 1) % n for i in range(n))], n)


def dihedral_group(n: int) -> list[tuple[int, ...]]:
    rot = tuple((i + 1) % n for i in range(n))
    ref = tuple((-i) % n for i in range(n))
    return group_closure([rot, ref], n)


def restrict(c: int, pts: tuple[int, ...]) -> int:
    """Pattern of c on the ordered point tuple pts, as a small integer."""
    q = 0
    for j, p in enumerate(pts):
        if (c >> p) & 1:
            q |= 1 << j
    return q


@dataclass
class CNF:
    nvars: int = 0
    clauses: list[list[int]] = field(default_factory=list)

    def new(self) -> int:
        self.nvars += 1
        return self.nvars

    def add(self, cl: list[int]) -> None:
        self.clauses.append(cl)

    def write(self, path: str, comments: list[str] | None = None) -> None:
        with open(path, "w") as f:
            for c in comments or []:
                f.write(f"c {c}\n")
            f.write(f"p cnf {self.nvars} {len(self.clauses)}\n")
            for cl in self.clauses:
                f.write(" ".join(map(str, cl)) + " 0\n")


def set_orbit_reps(n: int, size: int, group: list[tuple[int, ...]]) -> list[tuple[int, ...]]:
    """Orbit representatives of `size`-subsets; `group` may be generators only (BFS closure)."""
    seen = set()
    reps = []
    for s in itertools.combinations(range(n), size):
        if s in seen:
            continue
        reps.append(s)
        seen.add(s)
        stack = [s]
        while stack:
            t = stack.pop()
            for g in group:
                u = tuple(sorted(g[i] for i in t))
                if u not in seen:
                    seen.add(u)
                    stack.append(u)
    return reps


def encode(n: int, d: int, k: int, group: list[tuple[int, ...]] | None = None,
           zero: bool = False, lex: bool = False, max_size: int | None = None,
           lex_all: bool = False, maxdeg0: bool = False):
    """Return (cnf, concept_var) where concept_var[c] is the variable of concept c."""
    if group is None:
        group = [tuple(range(n))]
    ident = tuple(range(n))
    group = [g for g in group if g != ident] or [ident]
    trivial = group == [ident]
    if (zero or lex) and not trivial:
        raise ValueError("symmetry breaking is only implemented for the trivial group")
    if k - 1 > n:
        raise ValueError("need k-1 <= n")

    cnf = CNF()
    N = 1 << n
    concept_var = [0] * N
    orbit_reps = []
    for c in range(N):
        if concept_var[c]:
            continue
        v = cnf.new()
        orbit_reps.append(c)
        concept_var[c] = v
        stack = [c]
        while stack:  # BFS closure under the given permutations (generators suffice)
            e = stack.pop()
            for g in group:
                f = perm_concept(e, g)
                if not concept_var[f]:
                    concept_var[f] = v
                    stack.append(f)

    # nonempty
    cnf.add(sorted(set(concept_var)))

    # VC <= d
    for S in set_orbit_reps(n, d + 1, group):
        zs = [cnf.new() for _ in range(1 << (d + 1))]
        cnf.add(zs)
        for c in range(N):
            cnf.add([-zs[restrict(c, S)], -concept_var[c]])

    # TD >= k: for each (k-1)-set orbit rep T and each pattern q on T,
    # w[T,q] -> at least two concepts of C have pattern q on T;
    # for every concept c: x_c -> w[T, c|T].
    if k >= 1:
        for T in set_orbit_reps(n, k - 1, group):
            buckets: list[list[int]] = [[] for _ in range(1 << (k - 1))]
            for c in range(N):
                buckets[restrict(c, T)].append(concept_var[c])
            ws = []
            for lits in buckets:
                w = cnf.new()
                ws.append(w)
                # at-least-two over the list (repeated variables stand for distinct concepts)
                s_prev = None
                ts = []
                for i, lit in enumerate(lits):
                    if i > 0:
                        t = cnf.new()
                        cnf.add([-t, lit])
                        cnf.add([-t, s_prev])
                        ts.append(t)
                    if i < len(lits) - 1:
                        s = cnf.new()
                        if s_prev is None:
                            cnf.add([-s, lit])
                        else:
                            cnf.add([-s, s_prev, lit])
                        s_prev = s
                cnf.add([-w] + ts)
            for c in range(N):
                cnf.add([-concept_var[c], ws[restrict(c, T)]])

    if zero:
        cnf.add([concept_var[0]])

    if maxdeg0:
        # The zero concept has maximum degree in the one-inclusion graph of C.
        # Sound with `zero` (flip by a max-degree concept) and with `lex`
        # (point permutations fix 0 and preserve degrees).
        if not (trivial and zero):
            raise ValueError("maxdeg0 needs the trivial group and zero")
        from pysat.card import ITotalizer
        top = cnf.nvars
        neg0 = ITotalizer(lits=[-concept_var[1 << i] for i in range(n)], ubound=n, top_id=top)
        for cl in neg0.cnf.clauses:
            cnf.add(cl)
        top = max(top, neg0.top_id)
        for c in range(1, N):
            tot = ITotalizer(lits=[concept_var[c ^ (1 << i)] for i in range(n)], ubound=n, top_id=top)
            for cl in tot.cnf.clauses:
                cnf.add(cl)
            top = max(top, tot.top_id)
            # deg(c) >= t+1 (tot.rhs[t])  and  c in C  ->  deg(0) >= t+1, i.e. not (#false0 >= n-t)
            for t in range(n):
                j = n - t - 1
                cnf.add([-concept_var[c], -tot.rhs[t], -neg0.rhs[j]])
        cnf.nvars = top

    if lex:
        order = list(range(N))  # variable order: concepts by integer value
        swaps = [(i, j) for i in range(n) for j in range(i + 1, n)] if lex_all else \
                [(i, i + 1) for i in range(n - 1)]
        for i, j in swaps:
            perm = list(range(n))
            perm[i], perm[j] = perm[j], perm[i]
            perm = tuple(perm)
            pairs = [(concept_var[c], concept_var[perm_concept(c, perm)]) for c in order]
            pairs = [(a, b) for a, b in pairs if a != b]
            # (a_1..a_m) >=lex (b_1..b_m) with True > False
            e_prev = None
            for j, (a, b) in enumerate(pairs):
                # if prefix equal then a >= b, i.e. not (b and not a)
                base = [] if e_prev is None else [-e_prev]
                cnf.add(base + [a, -b])
                if j < len(pairs) - 1:
                    e = cnf.new()
                    # prefix-equal-through-j  <=  prefix-equal-through-(j-1) and a == b
                    cnf.add(base + [-a, -b, e])
                    cnf.add(base + [a, b, e])
                    e_prev = e

    if max_size is not None:
        from pysat.card import CardEnc, EncType
        # weight of an orbit variable = orbit size
        lits = [concept_var[c] for c in range(N)]
        enc = CardEnc.atmost(lits=lits, bound=max_size, top_id=cnf.nvars, encoding=EncType.seqcounter)
        for cl in enc.clauses:
            cnf.add(cl)
        cnf.nvars = max(cnf.nvars, enc.nv)

    return cnf, concept_var


def decode(model: set[int] | list[int], concept_var: list[int]) -> list[int]:
    pos = {v for v in model if v > 0}
    return [c for c, v in enumerate(concept_var) if v in pos]
