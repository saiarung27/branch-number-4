#!/usr/bin/env bash
# Planted errors. The unchanged copy must be accepted; every mutant must be
# rejected by the checksum guard or by the Lean kernel.
set -uo pipefail
bad=0
run() {
  local expect=$1 desc=$2 edit=$3
  local tmp; tmp=$(mktemp -d)
  cp -r Branch Branch.lean audit lean-toolchain "$tmp/"
  (cd "$tmp" && bash -c "$edit")
  mkdir -p "$tmp/out/Branch"
  local ok=1 where=""
  (cd "$tmp" && echo "$(cat audit/spec.sha256)  Branch/Spec.lean" | sha256sum -c --status -) || { ok=0; where="checksum guard"; }
  if [ $ok = 1 ]; then
    for unit in Spec Bound Extension Hadamard Witness Main; do
      (cd "$tmp" && LEAN_PATH="$tmp/out" lean -o "out/Branch/$unit.olean" "Branch/$unit.lean" >/dev/null 2>&1) || { ok=0; where="Lean, in Branch.$unit"; break; }
    done
  fi
  rm -rf "$tmp"
  local got; [ $ok = 1 ] && got=accepted || got=rejected
  if [ "$got" = "$expect" ]; then echo "  $got${where:+ by $where}, as required: $desc"; else echo "  UNEXPECTEDLY $got: $desc"; bad=1; fi
}
echo "Mutation tests"
run accepted "unchanged copy (control)" "true"
run rejected "extra word with one output bit flipped (71188 -> 70164)" "sed -i 's/71188/70164/g' Branch/Hadamard.lean"
run rejected "one Hadamard row changed in its lowest bit" "sed -i 's/472597/472596/' Branch/Hadamard.lean"
run rejected "second witness damaged (511 -> 0)" "sed -i 's/\[0, 511,/[0, 0,/' Branch/Witness.lean"
run rejected "per-column bound tightened from 128 to 127" "sed -i 's/(fun i j => delta (c i) (c j)) ≤ 128/(fun i j => delta (c i) (c j)) ≤ 127/' Branch/Bound.lean"
run rejected "planted claim: branch number 11 at 15 output bits" "printf '\nnamespace Branch\ntheorem planted : AtLeast (hsample 15) 11 := by\n  unfold AtLeast\n  decide +kernel\nend Branch\n' >> Branch/Main.lean"
run rejected "planted claim: distance 9 at length 17" "printf '\nnamespace Branch\ntheorem planted : Shortest 9 17 := by\n  refine ⟨⟨13, rfl, hsample 13, by unfold AtLeast; decide +kernel⟩, ?_⟩\n  intro n f h\n  have hb := bound (extend f) 10 (distance_extension f h)\n  omega\nend Branch\n' >> Branch/Main.lean"
run rejected "planted claim: maximum 10 at 14 output bits" "printf '\nnamespace Branch\ntheorem planted : Maximum 14 10 :=\n  ⟨⟨hsample 14, by unfold AtLeast; decide +kernel⟩, fun f r h => by have hb := bound f r h; omega⟩\nend Branch\n' >> Branch/Main.lean"
run rejected "statement file weakened (Maximum 14 9 -> Maximum 14 8)" "sed -i 's/Maximum 14 9 ∧/Maximum 14 8 ∧/' Branch/Spec.lean"
[ $bad = 0 ] && echo "All mutation tests behaved as required." || { echo "MUTATION TESTS FAILED"; exit 1; }
