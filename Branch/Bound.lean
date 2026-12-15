import Branch.Spec

/-!
# Upper bound by counting (Plotkin)

Sum `score f x y` over all 240 ordered pairs of distinct inputs. Each of the
`4 + n` coordinates splits the 16 codewords into `a` ones and `16 - a` zeros
and contributes `2·a·(16 - a) ≤ 128` to the sum. Hence `240·r ≤ 128·(4 + n)`
whenever the branch number is at least `r`.
-/
namespace Branch

theorem total_mono {n} (f g : Fin n → Nat) (h : ∀ i, f i ≤ g i) :
    total n f ≤ total n g := by
  induction n with
  | zero => exact Nat.le_refl 0
  | succ n ih =>
    simp only [total]
    exact Nat.add_le_add (ih _ _ (fun i => h i.castSucc)) (h _)

theorem total_add {n} (f g : Fin n → Nat) :
    total n (fun i => f i + g i) = total n f + total n g := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp only [total]
    rw [ih (fun i => f i.castSucc) (fun i => g i.castSucc)]
    omega

theorem total_mul {n} (f : Fin n → Nat) (a : Nat) :
    total n (fun i => f i * a) = total n f * a := by
  induction n with
  | zero => simp [total]
  | succ n ih =>
    simp only [total]
    rw [ih (fun i => f i.castSucc), Nat.add_mul]

theorem mul_total {n} (a : Nat) (f : Fin n → Nat) :
    total n (fun i => a * f i) = a * total n f := by
  simp only [Nat.mul_comm a, total_mul]

/-- Sum over all ordered pairs of inputs. -/
def pairs (g : Input → Input → Nat) : Nat := total 16 (fun i => total 16 (g i))

theorem pairs_add (f g : Input → Input → Nat) :
    pairs (fun i j => f i j + g i j) = pairs f + pairs g := by
  simp only [pairs, total_add]

theorem pairs_prod (f g : Input → Nat) :
    pairs (fun i j => f i * g j) = total 16 f * total 16 g := by
  simp only [pairs, mul_total, total_mul]

def flag (b : Bool) : Nat := if b then 1 else 0

theorem delta_split (a b : Bool) :
    delta a b = flag a * flag (!b) + flag (!a) * flag b := by
  cases a <;> cases b <;> rfl

/-- One coordinate contributes at most 128 to the pair sum. -/
theorem one_column (c : Input → Bool) :
    pairs (fun i j => delta (c i) (c j)) ≤ 128 := by
  let o := fun i => flag (c i)
  let z := fun i => flag (!(c i))
  have count : total 16 o + total 16 z = 16 := by
    rw [← total_add]
    have h : (fun i => o i + z i) = (fun _ => 1) := by
      funext i
      dsimp [o, z]
      cases c i <;> rfl
    rw [h]
    decide +kernel
  have best : ∀ a b : Fin 17, a.val + b.val = 16 →
      a.val * b.val + b.val * a.val ≤ 128 := by decide +kernel
  simp only [delta_split, pairs_add, pairs_prod]
  exact best ⟨total 16 o, by omega⟩ ⟨total 16 z, by omega⟩ count

theorem by_columns {n} (f : Input → Word n) :
    pairs (fun i j => hamming (f i) (f j)) ≤ n * 128 := by
  induction n with
  | zero =>
    have hh : ∀ x y : Word 0, hamming x y = 0 := fun _ _ => rfl
    simp only [hh]
    decide +kernel
  | succ n ih =>
    let g : Input → Word n := fun i k => f i k.castSucc
    let c : Input → Bool := fun i => f i (Fin.last n)
    change pairs (fun i j => hamming (g i) (g j) + delta (c i) (c j)) ≤ _
    rw [pairs_add, Nat.succ_mul]
    exact Nat.add_le_add (ih g) (one_column c)

def off (x y : Input) : Nat := if x = y then 0 else 1

/-- The counting bound: `240·r ≤ 128·(4 + n)`. -/
theorem bound {n} (f : Input → Word n) (r : Nat) (h : AtLeast f r) :
    240 * r ≤ (4 + n) * 128 := by
  have card : pairs off = 240 := by decide +kernel
  calc
    240 * r = pairs (fun x y => off x y * r) := by
      rw [← card]
      unfold pairs
      simp only [total_mul]
    _ ≤ pairs (score f) := by
      apply total_mono
      intro i
      apply total_mono
      intro j
      by_cases he : i = j
      · simp [off, he]
      · simpa [off, he] using h i j he
    _ ≤ (4 + n) * 128 := by
      unfold score
      rw [pairs_add, Nat.add_mul]
      exact Nat.add_le_add (by_columns inputWord) (by_columns f)

end Branch
