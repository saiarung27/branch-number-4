# Systematic codes below the Griesmer bound at distance 9 and 10

**Construction and proof for review · two maximal differential branch numbers · Lean 4.38.0-rc2, core library only**

**Archived research note.** [Version 1.0.0 on Zenodo](https://doi.org/10.5281/zenodo.25254940), published December 15, 2026 under CC BY 4.0, contains the five-page note and the complete source at commit `67c51d568305b1c6fee2c680742422a9f24c2e1e`. It includes AI-assistance disclosure and makes no priority or peer-review claim. [Citation metadata](CITATION.cff) is provided for reuse. All versions: [10.5281/zenodo.25254939](https://doi.org/10.5281/zenodo.25254939).

[![Verify proof](https://github.com/saiarung27/branch-number-4/actions/workflows/verify.yml/badge.svg)](https://github.com/saiarung27/branch-number-4/actions/workflows/verify.yml)

[Read the hand proof](docs/Proof.md) · [Check the frozen statements](Branch/Spec.lean) · [Inspect the run log](audit/verified.txt)

Take a Hadamard matrix of order 20 and keep 15 of its rows. Add one extra word. The result is a binary systematic code with 16 codewords, length 19 and minimum distance 10. Deleting one coordinate gives length 18 and minimum distance 9. Every linear code with these parameters needs one more coordinate.

In cryptographic terms, a map from 4 bits to 15 bits can have differential branch number 10, and a map from 4 bits to 14 bits can have 9. Both values are the largest possible.

## Why it matters

| Question | Previously | Here |
|---|---|---|
| Largest differential branch number, 4 → 14 bits | 8 or 9 (Canteaut–Rasoolzadeh 2026, Table 1) | **9** |
| Largest differential branch number, 4 → 15 bits | 9 or 10 (same table) | **10** |
| Shortest systematic code, 16 words, distance 9 | open (Guerrini–Meneghetti–Sala, case r = 3) | **18**, Griesmer gives 19 |
| Shortest systematic code, 16 words, distance 10 | open (same case) | **19**, Griesmer gives 20 |

Guerrini, Meneghetti and Sala showed that systematic codes can fall below the Griesmer bound at larger distances. They left distances 9 and 10 open. An earlier length-19 example with distance 10 by Bellini, Guerrini, Meneghetti and Sala is not systematic. Alderson (2026) showed that no binary code of size 2^k with distance at most 8 falls below the bound. So distance 9 is the first place this can happen, and it does.

## Follow the argument

1. **Count pairs.** Sum the distance over all 240 ordered pairs of distinct codewords. Each coordinate splits the 16 codewords into `a` ones and `16 − a` zeros and adds `2a(16 − a) ≤ 128`. Distance `r` at length `L` forces `240r ≤ 128L`.
2. **Read off the bounds.** Length 18 allows at most 9, and length 19 at most 10. Distance 10 needs length at least 19. Adding a parity bit turns distance 9 at length `L` into distance 10 at length `L + 1`, so distance 9 needs length at least 18.
3. **Start from a Hadamard code.** The 20 rows of a normalized order-20 Hadamard matrix, minus the constant column, are 20 words of length 19 at pairwise distance exactly 10.
4. **Make it systematic.** On the four low coordinates the 20 rows show 15 different patterns, and `0100` never occurs. Keep one row per pattern. One extra word, `71188`, supplies `0100` and stays at distance at least 10 from the others.
5. **Puncture.** Deleting the top coordinate gives distance 9 at length 18.

## Exact statement

[Spec.lean](Branch/Spec.lean) defines `AtLeast f d` (every pair of distinct inputs has input distance plus output distance at least `d`), `Maximum n d` and `Shortest d len`. The target is

```lean
def Target : Prop :=
  Maximum 14 9 ∧ Maximum 15 10 ∧ Shortest 9 18 ∧ Shortest 10 19
```

and `Branch.main : Target` proves it. `Branch.inputs_faithful` confirms that the input encoding covers every 4-bit tuple exactly once.

## Try it in Python

From the repository root, with Python 3 and no additional modules, run

```sh
python3 audit/check.py
```

[The check](audit/check.py) reads the tables directly from the Lean files. It restores the 20 × 20 Hadamard matrix and checks `HHᵀ = 20I`. It recomputes both branch numbers for both witnesses, the counting bounds and the Griesmer values, and confirms that two damaged tables fail.

## Recheck the proof

A fresh Linux checkout needs Git, Bash, Python 3 and Lean via elan. The toolchain is pinned in [lean-toolchain](lean-toolchain). There are no package dependencies. From the root run

```sh
lake build
lake env bash audit/verify.sh
```

[The script](audit/verify.sh) checks the SHA-256 of the statement file against [spec.sha256](audit/spec.sha256). It compiles every module in a temporary directory with warnings treated as errors and checks the exact axiom list of each result. It rejects `sorryAx`, `ofReduceBool` and `native_decide`. It runs a [kernel replay](audit/Replay.lean) of all 110 project declarations from core Lean, then the Python checks, then the mutation tests. The whole run takes about a minute. Replay uses the same Lean kernel. It is a second check of the proof objects, with no claim of independent human review.

`Branch.main` depends on the standard axioms `propext`, `Classical.choice` and `Quot.sound`. The branch-number checks and the Hadamard property use `propext` only.

| Where to inspect | Obligation |
|---|---|
| [Spec](Branch/Spec.lean) | Definitions and the four frozen statements |
| [Bound](Branch/Bound.lean) | Counting bound `240r ≤ 128(4 + n)` |
| [Extension](Branch/Extension.lean) | Parity extension from distance 9 to 10 |
| [Hadamard](Branch/Hadamard.lean) | The 20 rows, the extra word and both branch numbers |
| [Witness](Branch/Witness.lean) | An independent second witness from a SAT search |
| [Main](Branch/Main.lean) | The four results and the input encoding |
| [Entry point](Branch.lean) | Printed axioms |

## Planted errors

[mutate.sh](audit/mutate.sh) copies the project, changes one thing and rebuilds. The unchanged copy is accepted. Each of the following is rejected:

* the extra word with one output bit flipped,
* one Hadamard row changed in one bit,
* the second witness damaged,
* the per-coordinate bound tightened from 128 to 127,
* false claims of branch number 11 at 15 bits, distance 9 at length 17 and maximum 10 at 14 bits,
* a weakened statement file, caught by the checksum.

## What is not claimed

The same cells of Canteaut and Rasoolzadeh's table also bound the linear branch numbers of maps from 14 or 15 bits to 4 bits. Those values are not addressed here and remain open. Nothing here concerns dimensions other than 4. That the recipe worked for each order-20 Hadamard matrix tried (Paley I, Paley II, Williamson) is a computational observation outside the formal proof.

## Attribution and remaining review

This is a public AI-assisted research note offered for review. The second witness was found by a SAT search, and the first Lean proof was written with an OpenAI model. The Hadamard-plus-one-word construction was suggested by an AI agent and checked independently. Claude (Anthropic) restructured the proof, wrote the audit and reproduced every check above. **Priority is uncleared.** No earlier systematic code with these parameters was found in the papers citing Guerrini–Meneghetti–Sala, in Meneghetti's thesis or in Canteaut–Rasoolzadeh. That search was not exhaustive.

Human review should compare the definitions in [Spec.lean](Branch/Spec.lean) with the standard notion of differential branch number and of a systematic code, rerun the checks and verify the attribution.

## References

* A. Canteaut and S. Rasoolzadeh, *Vectorial Boolean functions with high linear and differential branch numbers*, IACR ePrint 2026/3157.
* E. Guerrini, A. Meneghetti and M. Sala, *On optimal nonlinear systematic codes*, IEEE Trans. Inf. Theory (2016), doi:10.1109/TIT.2016.2553142, arXiv:1506.03227, Theorem 38.
* E. Bellini, E. Guerrini, A. Meneghetti and M. Sala, *On the Griesmer bound for nonlinear codes*, arXiv:1502.07379, Example 1 and Conjecture 1.
* A. Meneghetti, *Optimal codes and entropy extractors*, PhD thesis, University of Trento (2017), doi:10.15168/11572_368164.
* T. L. Alderson, *Length-maximal codes over arbitrary alphabets: structure, distance distributions, and nonexistence*, arXiv:2604.03784.
* V. I. Levenshtein, *The application of Hadamard matrices to a problem in coding*, Problems of Cybernetics 5 (1964).

## License

The text, diagrams, formal proofs and verification scripts in this repository are licensed under CC BY 4.0, the same license as the archived version on Zenodo. See [LICENSE](LICENSE). Third-party works and tools keep their own licenses.
