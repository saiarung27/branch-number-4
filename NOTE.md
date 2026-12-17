# The VC-dimension-2 case of the recursive teaching dimension problem: a reduction and a computer search

*Working note, December 2026. Status: **partial**. The open problem is not solved here.*

## 1. Problem

For a finite concept class C ⊆ {0,1}^X, the teaching dimension TD(c, C) of a
concept c is the size of a smallest set T ⊆ X such that c is the only concept of
C that agrees with c on T. TD_min(C) is the minimum over c ∈ C. The recursive
teaching dimension is RTD(C) = max over subclasses C' ⊆ C of TD_min(C')
(Doliwa, Fan, Simon, Zilles 2014).

Chen, Cheng and Tang (NeurIPS 2016, §4) call the following "the simplest case
that is still open": give a tight bound on RTD(C) when VCD(C) = 2. The known range
is

    3 ≤ max{ RTD(C) : VCD(C) = 2 } ≤ 6,

with the lower bound from Warmuth's class (10 concepts on 5 points) and the upper
bound from their Theorem 3. Three preprints from December 2026 (arXiv 2612.20212,
2612.21318, 2612.23478) show that RTD is not O(VCD) for large VC dimension; they
say nothing about VCD = 2.

## 2. A sufficient condition for the tight bound 3

For Y ⊆ X and a pattern b ∈ {0,1}^Y, call C^Y_b = {c ∈ C : c|_Y = b} a
**|Y|-part** of C.

**P(k).** Every class C with VCD(C) ≤ 2, at least two concepts and at least k
points has a nonempty k-part of VC dimension ≤ 1.

**Lemma.** If P(k) holds then RTD(C) ≤ k + 1 for every class with VCD(C) ≤ 2.

*Proof.* Let C' ⊆ C with |C'| ≥ 2 (singletons have TD 0; if there are fewer than
k points, TD_min ≤ k trivially). VCD(C') ≤ 2, so P(k) gives a nonempty k-part
P = C'^Y_b with VCD(P) ≤ 1. If |P| = 1, Y teaches its concept. Otherwise, by
Kuhlmann's theorem (every class of VC dimension 1 has a concept with a teaching
set of size 1), some c ∈ P has a 1-point teaching set T within P; then Y ∪ T
teaches c within C', because a concept of C' that agrees with c on Y lies in P.
So TD_min(C') ≤ k + 1 for every subclass. ∎

This is the mechanism of Chen–Cheng–Tang's Lemma 4, which proves P(5) for VCD 2
by a pigeonhole argument on an inclusion-minimal 5-part (hence RTD ≤ 6).
**P(2) would give RTD ≤ 3 and, with Warmuth's class, settle the VCD-2 case:
the tight bound would be 3.**

## 3. Computer results

All searches are SAT instances solved with kissat 4.0.5; encodings, drivers and
logs are in this repository (`src/`, `explore/`, `results/`, `logs/`).

| statement | checked for | result |
|---|---|---|
| no class with VCD ≤ 2 and TD_min ≥ 4 (⇔ RTD ≤ 3 for VCD-2 classes) | all classes on ≤ 8 points | holds (n = 8 is new; Chen–Cheng–Tang checked n ≤ 7). Confirmed a second way: L(2) on 8 points (different encoding) + the Lemma |
| same | all classes on 9 points | **partial**: the cubes with deg(0) ∈ {6,7,8,9} are UNSAT (zero concept of maximum degree in the one-inclusion graph); cubes 0–5 were not finished |
| same | classes invariant under Z_n (n ≤ 15), 40+ other permutation groups (n ≤ 12), and Z_13⋊Z_3 and Z_13⋊Z_4 inside AGL(1,13) (13), PSL(2,13) (14), S_6 on pairs and Z_15⋊Z_4 (15), AGL(4,2) and Z_16⋊Z_4 (16), AGL(1,17) and Z_17⋊Z_8 (17), PSL(2,17) (18) | holds |
| P(2) | all classes on ≤ 7 points | holds |
| P(2) | all classes on 8 points | holds (implied by L(2) on 8 points, below) |
| L(2): a minimum-size nonempty 2-part has VCD ≤ 1 (implies P(2)) | all classes on ≤ 8 points | holds (n = 8: UNSAT, ~25 CPU-min) |
| P(2) | classes invariant under Z_n (n ≤ 15); S_5, D_5 on pairs (10); PSL(2,11), Z_3×Z_4 (12); Z_13⋊Z_3 (13; the Singer group of PG(2,3) with multiplier 3); PSL(2,13) (14); S_6 on pairs, Z_15⋊Z_4 (15); AGL(4,2), Z_16⋊Z_4, Z_4×Z_4 (16); PSL(2,17) (18) | holds (Z_2^4 on 16 points: timed out) |

**Which part to choose.** Kuhlmann's theorem (VCD 1) and Chen–Cheng–Tang's P(5)
are proved by taking an *inclusion-minimal* nonempty part and showing it cannot
shatter a pair. For VCD 2 this works for 5-parts but not below:

| statement (VCD ≤ 2) | k = 2 | k = 3 | k = 4 | k = 5 |
|---|---|---|---|---|
| an inclusion-minimal nonempty k-part has VCD ≤ 1 (`explore/minimal_part.py`) | fails (4 points) | fails (5 points) | fails (6 points) | holds on 7 points (theorem of CCT) |
| a minimum-**size** nonempty k-part has VCD ≤ 1, "L(k)" (`explore/minsize_part.py`) | holds, n ≤ 8 | holds, n ≤ 7 | holds, n ≤ 7 | (theorem) |

Example for k = 2: C = {0000, 0100, 0010, 1010, 0001, 1001, 0011, 0111} with
P = C^{{0,1}}_{00}. So the inclusion-minimal argument cannot be pushed below
k = 5, while the minimum-size choice is consistent with the conjecture
**L(2) ⇒ P(2) ⇒ RTD ≤ 3**.

**Cores and a caveat.** Minimal unsatisfiable cores of the L(2) instances on 5 and
6 points (`explore/core_parts.py`, `logs/core_parts.log`) use only the size
constraints of parts over pairs *disjoint from Y* (the four Z-parts, and on 6 points
some parts over {z, w}). Indeed the variant "L'(2)" that keeps only those
constraints also holds for n ≤ 7. But these small cases lean on the
Sauer–Shelah room: if P shatters Z then every Z-part has ≥ |P| ≥ 4 concepts, so
|C| ≥ 16, while |C| ≤ 1 + n + C(n,2) (= 16, 22, 29, 37, 46 for n = 5..9). A
counterexample to P(2), L(2) or RTD ≤ 3 may simply need more room than 8 or 9
points give, so the small-n evidence is weaker than it looks. The symmetric
searches (group-invariant classes up to 18 points) are the main evidence at
larger n.

A weighted local relaxation of L(2) (project onto s points, keep the part-size
inequalities and VCD ≤ 2 of the support; `explore/weighted_local.py`, z3) is
feasible for every s, so L(2) cannot be proved by looking at a bounded number of
points with multiplicities alone.

## 4. Validation

* On 4 points, model counts of the main encoding equal brute-force counts for every
  d ≤ 3, k ≤ 4, unrestricted and cyclic (`tests/test_encoder.py`).
* The P(2) encodings reproduce the brute-force facts on 4 points: the only class
  in which every nonempty 2-part shatters a pair is {0,1}^4 (VC dimension 4)
  (`tests/test_small_part.py`).
* The main search rediscovers Warmuth's class (n = 5) and a VCD-3 class with
  RTD 5 on 12 points (as in Chen–Cheng–Tang), and reproduces their n = 7 UNSAT.
* Every satisfying assignment is re-checked by an independent brute-force checker.
* Symmetry breaking (zero concept, lex-leader on transpositions, maximum degree of
  the zero concept, degree cubes) is argued sound in the code docstrings.

Not yet done: independent checking of the UNSAT answers via DRAT proofs.

## 5. What would finish the problem

* A proof of P(2) (or directly of TD_min ≤ 3 for VCD-2 classes): the answer would
  be **3**.
* Or a VCD-2 class with TD_min ≥ 4. By the table above it needs at least 9 points
  (on exactly 9 points its one-inclusion graph would have maximum degree ≤ 5) and
  cannot be invariant under any of the groups listed; the answer would then be
  4, 5 or 6.
