import Branch.Spec

/-!
# Main construction: an order-20 Hadamard code plus one word

`rows` lists 20 binary words of length 19 that are pairwise at distance
exactly 10. Prepending a constant coordinate and writing `0 ↦ +1`,
`1 ↦ -1` gives a 20 × 20 Hadamard matrix. On the four low coordinates,
15 of the rows show 15 different patterns. The missing pattern `0100`
(input 4) is supplied by one extra word, `71188`. The resulting 16 words are
systematic on the four low bits, with minimum distance 10 at length 19.
Dropping the top bit leaves minimum distance 9 at length 18.
-/
namespace Branch

set_option maxRecDepth 18000

/-- The 20 rows, constant coordinate removed. -/
def rows : List Nat :=
  [0, 22427, 44854, 89708, 110767, 179416, 193377, 199411, 221534, 249221,
   273357, 317527, 358832, 361849, 386754, 398822, 420907, 443068, 472597, 498442]

def extraWord : Nat := 71188

/-- The 16 codewords of length 19, ordered by their four low bits. -/
def codewords : List Nat :=
  [358832, 193377, 386754, 199411, 71188, 249221, 398822, 317527,
   179416, 361849, 498442, 420907, 443068, 273357, 221534, 110767]

def dist19 (a b : Nat) : Nat := hamming (bits 19 a) (bits 19 b)

theorem rows_equidistant :
    ∀ i j : Fin 20, i ≠ j → dist19 (rows.get ⟨i.val, by simp [rows]⟩)
      (rows.get ⟨j.val, by simp [rows]⟩) = 10 := by
  decide +kernel

/-- Every codeword except the extra one is a row of the Hadamard code. -/
theorem base_words_are_rows :
    ∀ x : Fin 16, x.val ≠ 4 → codewords.get ⟨x.val, by simp [codewords]⟩ ∈ rows := by
  decide +kernel

theorem extra_is_input_four : codewords.get ⟨4, by decide⟩ = extraWord := rfl

/-- The codeword for input `x` has `x` in its four low bits. -/
theorem systematic :
    ∀ x : Fin 16, codewords.get ⟨x.val, by simp [codewords]⟩ % 16 = x.val := by
  decide +kernel

/-- Output table: the 15 high bits of each codeword. -/
def hentries : List Nat := codewords.map (· / 16)

def hsample (n : Nat) (x : Input) : Word n :=
  bits n (hentries.get ⟨x.val, by simp [hentries, codewords]⟩)

theorem hcheck15 : AtLeast (hsample 15) 10 := by
  unfold AtLeast
  decide +kernel

/-- Reading only the 14 low output bits punctures the top bit. -/
theorem hcheck14 : AtLeast (hsample 14) 9 := by
  unfold AtLeast
  decide +kernel

end Branch
