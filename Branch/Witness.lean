import Branch.Spec

/-!
# Second, independent witness

The map found first by a SAT search. Its codes are not equivalent to the
Hadamard construction: here every codeword has exactly one partner at
distance 12, whereas 15 of the Hadamard codewords are mutually at distance 10.
-/
namespace Branch

set_option maxRecDepth 18000

def entries : List Nat :=
  [0, 511, 7711, 30001, 8161, 30795, 25485, 19122,
   26215, 22232, 22982, 11112, 19772, 13078, 13482, 11477]

def sample (n : Nat) (x : Input) : Word n :=
  bits n (entries.get ⟨x.val, x.isLt⟩)

theorem check15 : AtLeast (sample 15) 10 := by
  unfold AtLeast
  decide +kernel

theorem check14 : AtLeast (sample 14) 9 := by
  unfold AtLeast
  decide +kernel

end Branch
