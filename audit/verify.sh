#!/usr/bin/env bash
# Run from the repository root with "lake env bash audit/verify.sh".
set -euo pipefail
work=$(mktemp -d)
trap 'rm -rf "$work"' EXIT
mkdir -p "$work/Branch"
export LEAN_PATH="$work:${LEAN_PATH:-}"
lean --version
echo "Checking the frozen statement file"
echo "$(cat audit/spec.sha256)  Branch/Spec.lean" | sha256sum -c -
for unit in Spec Bound Extension Hadamard Witness Main; do
    echo "Checking Branch.$unit"
    lean -DwarningAsError=true -o "$work/Branch/$unit.olean" "Branch/$unit.lean"
done
lean -DwarningAsError=true -o "$work/Branch.olean" Branch.lean | tee "$work/check.log"
grep -Fqx "'Branch.main' depends on axioms: [propext, Classical.choice, Quot.sound]" "$work/check.log"
grep -Fqx "'Branch.second_witness' depends on axioms: [propext, Classical.choice]" "$work/check.log"
grep -Fqx "'Branch.inputs_faithful' depends on axioms: [propext, Classical.choice, Quot.sound]" "$work/check.log"
grep -Fqx "'Branch.rows_equidistant' depends on axioms: [propext, Classical.choice]" "$work/check.log"
grep -Fqx "'Branch.base_words_are_rows' depends on axioms: [propext]" "$work/check.log"
grep -Fqx "'Branch.systematic' depends on axioms: [propext]" "$work/check.log"
! grep -Eq "sorryAx|ofReduceBool|native_decide" "$work/check.log" Branch/*.lean Branch.lean
lean --run audit/Replay.lean
python3 audit/check.py
bash audit/mutate.sh
echo "ALL CHECKS PASSED"
