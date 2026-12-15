import Branch.Extension
import Branch.Hadamard
import Branch.Witness

/-!
# Main results
-/
namespace Branch

set_option maxRecDepth 18000

theorem maxDBN_4_14 : Maximum 14 9 :=
  ⟨⟨hsample 14, hcheck14⟩, fun f r h => by have hb := bound f r h; omega⟩

theorem maxDBN_4_15 : Maximum 15 10 :=
  ⟨⟨hsample 15, hcheck15⟩, fun f r h => by have hb := bound f r h; omega⟩

theorem shortest9 : Shortest 9 18 := by
  refine ⟨⟨14, rfl, hsample 14, hcheck14⟩, ?_⟩
  intro n f h
  have hb := bound (extend f) 10 (distance_extension f h)
  omega

theorem shortest10 : Shortest 10 19 := by
  refine ⟨⟨15, rfl, hsample 15, hcheck15⟩, ?_⟩
  intro n f h
  have hb := bound f 10 h
  omega

/-- All four results. -/
theorem main : Target := ⟨maxDBN_4_14, maxDBN_4_15, shortest9, shortest10⟩

/-- The second witness also attains both values. -/
theorem second_witness : AtLeast (sample 14) 9 ∧ AtLeast (sample 15) 10 :=
  ⟨check14, check15⟩

theorem inputs_faithful : InputsFaithful := by
  constructor
  · have : ∀ x y : Input, x ≠ y → inputWord x ≠ inputWord y := by
      intro x y ne h
      have d : ∀ x y : Input, x ≠ y → 0 < hamming (inputWord x) (inputWord y) := by
        decide +kernel
      have z : ∀ i : Input, hamming (inputWord i) (inputWord i) = 0 := by decide +kernel
      have := d x y ne
      rw [h, z] at this
      exact Nat.lt_irrefl 0 this
    intro x y h
    exact Classical.byContradiction (fun ne => this x y ne h)
  · have fill : ∀ a b c d : Bool, ∃ i : Input,
        inputWord i 0 = a ∧ inputWord i 1 = b ∧ inputWord i 2 = c ∧ inputWord i 3 = d := by
      intro a b c d
      refine ⟨⟨(flag a + 2 * flag b + 4 * flag c + 8 * flag d) % 16, Nat.mod_lt _ (by decide)⟩, ?_⟩
      cases a <;> cases b <;> cases c <;> cases d <;> decide +kernel
    intro w
    obtain ⟨i, h0, h1, h2, h3⟩ := fill (w 0) (w 1) (w 2) (w 3)
    refine ⟨i, ?_⟩
    funext j
    have split : j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 := by omega
    rcases split with h | h | h | h <;> subst j <;> assumption

end Branch
