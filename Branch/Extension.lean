import Branch.Bound

/-!
# Parity extension

Appending one parity bit to every codeword turns odd distances into even
ones, so a code with distance at least 9 becomes one with distance at least
10 and length one more.
-/
namespace Branch

def weight {n : Nat} (x : Word n) : Nat := total n (fun i => flag (x i))

theorem parity {n : Nat} (u v : Word n) :
    hamming u v % 2 = (weight u + weight v) % 2 := by
  induction n with
  | zero => rfl
  | succ n ih =>
    let a : Word n := fun i => u i.castSucc
    let b : Word n := fun i => v i.castSucc
    let c := u (Fin.last n)
    let d := v (Fin.last n)
    change (hamming a b + delta c d) % 2 =
           (weight a + flag c + (weight b + flag d)) % 2
    have prev := ih a b
    have same : delta c d % 2 = (flag c + flag d) % 2 := by
      cases c <;> cases d <;> rfl
    omega

def extend {n} (f : Input → Word n) (x : Input) : Word (n + 1) :=
  Fin.lastCases (decide ((weight (inputWord x) + weight (f x)) % 2 = 1)) (f x)

theorem distance_extension {n} (f : Input → Word n) (h : AtLeast f 9) :
    AtLeast (extend f) 10 := by
  intro x y ne
  have prev := h x y ne
  have hext : hamming (extend f x) (extend f y) =
      hamming (f x) (f y) + delta
        (decide ((weight (inputWord x) + weight (f x)) % 2 = 1))
        (decide ((weight (inputWord y) + weight (f y)) % 2 = 1)) := by
    simp only [hamming, total, extend, Fin.lastCases_castSucc, Fin.lastCases_last]
  unfold score at *
  rw [hext]
  have p := parity (inputWord x) (inputWord y)
  have t := parity (f x) (f y)
  unfold delta
  split
  · rename_i hh
    simp only [decide_eq_decide] at hh
    omega
  · omega

end Branch
