# rtd-vc2-search

SAT search for concept classes of VC dimension 2 whose recursive teaching
dimension (RTD) is at least 4.

## The question

Chen, Cheng and Tang (NeurIPS 2016, ECCC TR16-065, Section 4) write that "the
simplest case that is still open is to give a tight bound on RTD(C) when
VCD(C) = 2". Since then the known range has been

    3  <=  max { RTD(C) : VCD(C) = 2 }  <=  6.

The lower bound is Warmuth's class (10 concepts on 5 points, every concept has
teaching dimension 3; Doliwa, Fan, Simon, Zilles, JMLR 2014). The upper bound is
Theorem 3 of Chen–Cheng–Tang. In December 2026 three preprints refuted the
conjecture RTD = O(VCD) for *large* VC dimension (arXiv 2612.20212,
2612.21318, 2612.23478); none of them treats VC dimension 2.

This repository asks: is there a VC-2 class with RTD >= 4?

## Reduction to SAT

RTD(C) = max over subclasses C' of TD_min(C') (Doliwa et al. 2014), and VC
dimension does not grow when passing to a subclass. So

> some VC-2 class has RTD >= 4  <=>  some class with VCD <= 2 has every concept of
> teaching dimension >= 4.

For a fixed number n of points this is a SAT instance (`src/encode.py`): one
variable per concept in {0,1}^n, and

* **VC <= 2** – for every 3-set S of points some pattern on S is missing;
* **TD >= 4** – for every concept c in the class and every 3-set T, another
  concept of the class agrees with c on T (subsets of non-teaching sets are
  non-teaching, so 3-sets suffice);
* the class is nonempty.

Optional restrictions/symmetry breaking (all sound, see docstrings):

* `zero` – the all-zero concept is in C (XOR with a fixed concept preserves VC
  dimension and teaching dimensions);
* `lex`, `lex-all` – lex-leader constraints for adjacent / all transpositions of
  points;
* `maxdeg0` – the zero concept has maximum degree in the one-inclusion graph;
* `--group` / `--lib` – only classes invariant under a permutation group of the
  points (a *restriction*: UNSAT then only excludes invariant classes).

## Validation

* `tests/test_encoder.py` – on 4 points, for every d <= 3 and k <= 4 the number of
  models of the CNF (projected to concept variables) equals the brute-force
  number of classes with VCD <= d and TD_min >= k, both unrestricted and
  cyclic-invariant; with each symmetry-breaking option the CNF is satisfiable
  exactly when such a class exists. **All 20 cases agree.**
* The search rediscovers Warmuth's class (n = 5, k = 3) and reproduces the 2016
  SAT result that no VC-2 class with RTD >= 4 lives on 7 points.
* With cyclic invariance it finds a VC-3 class with RTD 5 on 12 points (112
  concepts), matching the class C_0 of Chen–Cheng–Tang.
* Every SAT answer is decoded and re-checked by an independent brute-force
  checker (`src/check.py`) that shares no code with the encoder.

## Results so far

See `results/SUMMARY.md` (generated) for every run and `NOTE.md` for the
write-up. Headline:

| search | result |
|---|---|
| all classes on <= 8 points | **none** with VCD <= 2 and TD_min >= 4 (n = 8 is new; Chen–Cheng–Tang report n <= 7 for this case) |
| all classes on 9 points | partial: cubes deg(0) = 6..9 UNSAT, cubes 0..5 unfinished (`src/cubes.py`, `logs/cubes_n9/`) |
| cyclic-invariant classes, n <= 15 | none |
| classes invariant under 40+ other groups, n <= 12, and larger groups up to 18 points (PSL(2,17), AGL(1,17), AGL(4,2), S_6 on pairs, ...) | none |

These are computational evidence that the tight value might be 3, **not** a
proof: a counterexample could need more points (the VC-3 / RTD-5 example needs
12).

## A sufficient condition (see NOTE.md)

If every VC-2 class with >= 2 concepts has a nonempty 2-part (fix 2 points to a
pattern) of VC dimension <= 1 — statement **P(2)** — then RTD <= 3 for all VC-2
classes and the tight bound is 3. The 2016 bound of 6 is this argument with 5-parts.

| exploration (`explore/`) | result |
|---|---|
| P(2), all classes on <= 8 points | holds (n = 8 via L(2)) |
| P(2), cyclic classes n <= 14, plus 15 other groups up to 18 points | holds |
| L(2): a minimum-*size* nonempty 2-part has VCD <= 1 (implies P(2)), n <= 8 | holds; 3- and 4-parts also hold for n <= 7 |
| same for *inclusion-minimal* k-parts | fails for k <= 4 (small examples), holds for k = 5 on 7 points — so Chen–Cheng–Tang's k = 5 is optimal for that argument |
| weighted local relaxation of L(2) (z3) | feasible for every number of points, so no finite-projection proof |

## Reproduce

```sh
pip install python-sat            # for the 4-point cross-check and cardinality options
# kissat 4.0.x on PATH or KISSAT=/path/to/kissat
python3 tests/test_encoder.py
python3 src/search.py --n 7 --k 4 --zero --lex            # UNSAT in seconds
python3 src/search.py --n 8 --k 4 --zero --lex            # UNSAT, ~6 min
python3 src/search.py --n 14 --k 4 --group cyclic         # UNSAT, ~2 min
python3 src/search.py --n 12 --d 3 --k 5 --group cyclic   # SAT: VC-3 class with RTD 5
python3 src/cubes.py --n 9 --k 4 && ./run_cubes.sh        # n = 9, all classes
python3 src/summarize.py
```

## References

* X. Chen, Y. Cheng, B. Tang. On the Recursive Teaching Dimension of VC Classes. NeurIPS 2016; ECCC TR16-065.
* T. Doliwa, G. Fan, H. U. Simon, S. Zilles. Recursive teaching dimension, VC-dimension and sample compression. JMLR 15, 2014.
* H. U. Simon, S. Zilles. Open Problem: Recursive Teaching Dimension Versus VC Dimension. COLT 2015.
* L. Hu, R. Wu, T. Li, L. Wang. Quadratic Upper Bound for Recursive Teaching Dimension of Finite VC Classes. COLT 2017.
