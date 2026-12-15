/-!
# Frozen statements

Definitions and the four target statements. No proofs live here.
`audit/verify.sh` compares the SHA-256 of this file with `audit/spec.sha256`,
so a proof module cannot weaken a statement without failing the audit.

Conventions. A map has four input bits and `n` output bits. Bit zero is the
low bit. A word of length `n` is its `n` Boolean coordinates. The
differential branch number of `f` is the least value of
`hamming x y + hamming (f x) (f y)` over distinct inputs, which is also the
minimum distance of the systematic code `{(x, f x)}` of length `4 + n`.
-/
namespace Branch

abbrev Input := Fin 16
abbrev Word (n : Nat) := Fin n → Bool

def bits (n v : Nat) : Word n := fun i => v.testBit i.val
def inputWord (x : Input) : Word 4 := bits 4 x.val
def delta (a b : Bool) : Nat := if a = b then 0 else 1

def total : (n : Nat) → (Fin n → Nat) → Nat
  | 0, _ => 0
  | n+1, f => total n (fun i => f i.castSucc) + f (Fin.last n)

def hamming {n : Nat} (u v : Word n) : Nat :=
  total n (fun k => delta (u k) (v k))

/-- Input distance plus output distance. -/
def score {n : Nat} (f : Input → Word n) (x y : Input) : Nat :=
  hamming (inputWord x) (inputWord y) + hamming (f x) (f y)

/-- The differential branch number of `f` is at least `d`. -/
def AtLeast {n : Nat} (f : Input → Word n) (d : Nat) : Prop :=
  ∀ x y : Input, x ≠ y → d ≤ score f x y

/-- The largest differential branch number of a map from 4 to `n` bits is `d`. -/
def Maximum (n d : Nat) : Prop :=
  (∃ f : Input → Word n, AtLeast f d) ∧
  ∀ f : Input → Word n, ∀ r : Nat, AtLeast f r → r ≤ d

/-- The shortest binary systematic code with 16 codewords and minimum
distance `d` has length `len`. -/
def Shortest (d len : Nat) : Prop :=
  (∃ n, 4 + n = len ∧ ∃ f : Input → Word n, AtLeast f d) ∧
  (∀ n, ∀ f : Input → Word n, AtLeast f d → len ≤ 4 + n)

/-- The four results. -/
def Target : Prop :=
  Maximum 14 9 ∧ Maximum 15 10 ∧ Shortest 9 18 ∧ Shortest 10 19

/-- The encoding of inputs covers every 4-bit tuple exactly once. -/
def InputsFaithful : Prop :=
  (∀ x y : Input, inputWord x = inputWord y → x = y) ∧
  (∀ w : Word 4, ∃ i : Input, inputWord i = w)

end Branch
