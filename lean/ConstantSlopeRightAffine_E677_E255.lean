import FormalConjectures.Other.EquationalTheories_677_255
import Mathlib.Tactic

/-!
# Constant-slope right-affine E677 magmas satisfy E255 (partial result for ETP Problem 8.1)

If `y ◇ x = a * x + B y` on a finite field (constant slope `a ≠ 0`) and E677 holds, then `B` is injective,
hence surjective, and every point has a left fixer: E255 holds.
Verified with Lean 4 (v4.33.1) + Mathlib against the `Equation677` / `Equation255` definitions of
formal-conjectures.  This does NOT solve the open problem: it only treats one class of magmas.
The first four lemmas are the standard row lemmas (same proofs as `reductions/...R1.lean`).
-/

open EquationalTheories_677_255

namespace OMA.Scratch677

/-- E677 makes every left translation surjective. -/
lemma left_surjective' {G : Type} [Magma G] (h : Equation677 G) (y : G) :
    Function.Surjective (fun x : G => y ◇ x) := by
  intro x
  exact ⟨x ◇ ((y ◇ x) ◇ y), (h x y).symm⟩

lemma left_injective' {G : Type} [Magma G] [Finite G] (h : Equation677 G) (y : G) :
    Function.Injective (fun x : G => y ◇ x) :=
  (Finite.injective_iff_surjective).mpr (left_surjective' h y)

/-- A point fixed on the left is fixed by exactly one candidate, namely (x ◇ x) ◇ x. -/
lemma diagonal_preimage' {G : Type} [Magma G] [Finite G]
    (h : Equation677 G) {x y : G} (hy : y ◇ x = x) : y = (x ◇ x) ◇ x := by
  have hx : x ◇ (x ◇ y) = x := by
    have hh := h x y
    rw [hy] at hh
    exact left_injective' h y (hh.symm.trans hy.symm)
  apply left_injective' h x
  apply left_injective' h x
  exact hx.trans (h x x)

/-- A left fixer for `x` gives E255 at `x`. -/
lemma e255_of_fixer {G : Type} [Magma G] [Finite G] (h : Equation677 G) (x : G)
    (y : G) (hy : y ◇ x = x) : x = ((x ◇ x) ◇ x) ◇ x := by
  rw [diagonal_preimage' h hy] at hy
  exact hy.symm

/-- E677 cancelled by the row of `a`. -/
lemma cancelled {G : Type} [Magma G] [Finite G] (h : Equation677 G) (a b : G) :
    (a ◇ b) ◇ ((a ◇ (a ◇ b)) ◇ a) = b :=
  left_injective' h a (h (a ◇ b) a).symm

/-- **Row rigidity** (every finite E677 magma): two rows sharing two successive arrows coincide.
So for every `p`, the map `a ↦ (a ◇ p, a ◇ (a ◇ p))` is injective. -/
theorem row_rigidity {G : Type} [Magma G] [Finite G] (h : Equation677 G) {a a' p : G}
    (h1 : a ◇ p = a' ◇ p) (h2 : a ◇ (a ◇ p) = a' ◇ (a' ◇ p)) : a = a' := by
  have e1 := cancelled h a p
  have e2 := cancelled h a' p
  rw [← h2, ← h1] at e2
  have hr : (a ◇ (a ◇ p)) ◇ a = (a ◇ (a ◇ p)) ◇ a' :=
    left_injective' h (a ◇ p) (e1.trans e2.symm)
  have e3 := cancelled h (a ◇ (a ◇ p)) a
  have e4 := cancelled h (a ◇ (a ◇ p)) a'
  rw [hr] at e3
  exact e3.symm.trans e4

/-- **Constant-slope right-affine E677 magmas satisfy E255.** -/
theorem constant_slope_right_affine {F : Type} [Field F] [Fintype F] [Magma F]
    (a : F) (ha : a ≠ 0) (B : F → F) (hmul : ∀ y x : F, y ◇ x = a * x + B y)
    (h677 : Equation677 F) : Equation255 F := by
  -- E677 at (x, y), expanded.
  have key : ∀ x y : F, x = a * (a * (a * y + B (a * x + B y)) + B x) + B y := by
    intro x y
    have h := h677 x y
    simp only [hmul] at h
    exact h
  -- B is injective: compare the equations for y and y' with B y = B y'.
  have hBinj : Function.Injective B := by
    intro y y' hyy
    have h1 := key 0 y
    have h2 := key 0 y'
    rw [← hyy] at h2
    have hz : a ^ 3 * (y - y') = 0 := by
      linear_combination h2 - h1
    rcases mul_eq_zero.mp hz with h4 | h4
    · exact absurd h4 (pow_ne_zero 3 ha)
    · exact sub_eq_zero.mp h4
  have hBsurj : Function.Surjective B := (Finite.injective_iff_surjective).mp hBinj
  intro x
  obtain ⟨y, hy⟩ := hBsurj ((1 - a) * x)
  apply e255_of_fixer h677 x y
  rw [hmul, hy]; ring

end OMA.Scratch677

#print axioms OMA.Scratch677.constant_slope_right_affine
#print axioms OMA.Scratch677.row_rigidity
