import FormalConjectures.Other.EquationalTheories_677_255
import Mathlib.Tactic

/-!
# Medial E677 magmas satisfy E255  (a reduction of ETP problem 8.1 to "finite E677 magmas are medial")

**Theorem.**  Let `G` be a magma (no finiteness) whose left translations `x ↦ y ◇ x` are injective, satisfying
Equation 677 (`x = y ◇ (x ◇ ((y ◇ x) ◇ y))`) and the medial law `(a ◇ b) ◇ (c ◇ d) = (a ◇ c) ◇ (b ◇ d)`.
Then `G` satisfies Equation 255 (`x = ((x ◇ x) ◇ x) ◇ x`).

For finite magmas the injectivity of the rows follows from E677, so:

**Corollary.**  Every finite E677 magma that is medial satisfies E255.  Hence a finite counterexample to
"E677 ⟹ E255" (ETP problem 8.1) must be a *non-medial* finite E677 magma.

The proof is short.  Write `y \ x` for the preimage of `x` under the row of `y`; E677 gives `y \ x = x ◇ ((y ◇ x) ◇ y)`.
* (F1 lemmas)  `x \ (y \ x) = (y ◇ x) ◇ y`  and  `(x \ y) \ (x \ (x \ y)) = y ◇ x`.
* (medial)     `x ◇ (y ◇ z) = (w ◇ y) ◇ ((w \ x) ◇ z)`, hence  `a \ ((b ◇ c) ◇ d) = c ◇ ((b \ a) \ d)`.
* Put `q = (x ◇ x) ◇ x = x \ (x \ x)`.  The medial identity gives `(x \ x) \ q = x ◇ (q \ x)`,
  the F1 lemma gives `(x \ x) \ q = x ◇ x`, and the row of `x` is injective, so `x = q \ x`, i.e. `q ◇ x = x`.

SAT evidence (CaDiCaL, no certificates): "E677 ∧ ¬medial" is UNSAT for every E677 magma of order ≤ 9, and no
non-medial E677 magma is known.  Verified with Lean 4 + Mathlib against the `Equation677` / `Equation255` definitions
of formal-conjectures.  This does NOT solve the open problem.
-/

open EquationalTheories_677_255

namespace OMA.Medial677

/-- The medial (entropic) law, ETP equation 951. -/
def MedialLaw (G : Type) [Magma G] : Prop :=
  ∀ a b c d : G, (a ◇ b) ◇ (c ◇ d) = (a ◇ c) ◇ (b ◇ d)

/-- Left division: `ldiv y x` is the preimage of `x` under the row of `y` (written `y \ x`). -/
def ldiv {G : Type} [Magma G] (y x : G) : G := x ◇ ((y ◇ x) ◇ y)

/-- E677 makes every left translation surjective. -/
lemma left_surjective' {G : Type} [Magma G] (h : Equation677 G) (y : G) :
    Function.Surjective (fun x : G => y ◇ x) :=
  fun x => ⟨x ◇ ((y ◇ x) ◇ y), (h x y).symm⟩

/-- In the finite case every left translation is bijective. -/
lemma left_injective' {G : Type} [Magma G] [Finite G] (h : Equation677 G) (y : G) :
    Function.Injective (fun x : G => y ◇ x) :=
  (Finite.injective_iff_surjective).mpr (left_surjective' h y)

section Basic
variable {G : Type} [Magma G]
variable (h : Equation677 G) (hinj : ∀ y : G, Function.Injective (fun x : G => y ◇ x))
include h hinj

omit hinj in
/-- `y ◇ (y \ x) = x`. -/
lemma mul_ldiv (y x : G) : y ◇ ldiv y x = x := (h x y).symm

/-- `y \ (y ◇ x) = x`. -/
lemma ldiv_mul (y x : G) : ldiv y (y ◇ x) = x := by
  apply hinj y
  show y ◇ ldiv y (y ◇ x) = y ◇ x
  rw [mul_ldiv h]

/-- The preimage is unique: if `y ◇ u = x` then `u = y \ x`. -/
lemma eq_ldiv_of_eq {y u x : G} (hyu : y ◇ u = x) : u = ldiv y x := by
  apply hinj y
  show y ◇ u = y ◇ ldiv y x
  rw [mul_ldiv h, hyu]

/-- **F1 lemma (a).**  `x \ (y \ x) = (y ◇ x) ◇ y`. -/
lemma ldiv_ldiv (x y : G) : ldiv x (ldiv y x) = (y ◇ x) ◇ y :=
  (eq_ldiv_of_eq h hinj (y := x) (show x ◇ ((y ◇ x) ◇ y) = ldiv y x from rfl)).symm

omit hinj in
/-- **F1 lemma (b).**  `y \ (y \ x) = (y \ x) ◇ (x ◇ y)`. -/
lemma ldiv_ldiv' (y x : G) : ldiv y (ldiv y x) = ldiv y x ◇ (x ◇ y) := by
  show ldiv y x ◇ ((y ◇ ldiv y x) ◇ y) = _
  rw [mul_ldiv h]

/-- **F1 lemma (c).**  `(x \ y) \ (x \ (x \ y)) = y ◇ x`. -/
lemma ldiv_ldiv_ldiv (x y : G) : ldiv (ldiv x y) (ldiv x (ldiv x y)) = y ◇ x := by
  rw [ldiv_ldiv' h, ldiv_mul h hinj]

omit hinj in
/-- **Medial identity.**  `x ◇ (y ◇ z) = (w ◇ y) ◇ ((w \ x) ◇ z)` for every `w`. -/
lemma mul_mul_ldiv (hmed : MedialLaw G) (x y z w : G) :
    x ◇ (y ◇ z) = (w ◇ y) ◇ ((ldiv w x) ◇ z) := by
  rw [hmed w y (ldiv w x) z, mul_ldiv h]

omit hinj in
/-- Consequence:  `x ◇ (y ◇ ((z \ x) \ w)) = (z ◇ y) ◇ w`. -/
lemma mul_mul_ldiv' (hmed : MedialLaw G) (x y z w : G) :
    x ◇ (y ◇ (ldiv (ldiv z x) w)) = (z ◇ y) ◇ w := by
  rw [mul_mul_ldiv h hmed x y (ldiv (ldiv z x) w) z, mul_ldiv h]

/-- **Key identity.**  `a \ ((b ◇ c) ◇ d) = c ◇ ((b \ a) \ d)`. -/
lemma ldiv_mul_mul (hmed : MedialLaw G) (a b c d : G) :
    ldiv a ((b ◇ c) ◇ d) = c ◇ ldiv (ldiv b a) d :=
  (eq_ldiv_of_eq h hinj (y := a) (mul_mul_ldiv' h hmed a c b d)).symm

end Basic

/-- **Theorem.**  An E677 magma with injective rows that is medial satisfies E255 (no finiteness needed). -/
theorem e255_of_medial {G : Type} [Magma G] (hmed : MedialLaw G) (h : Equation677 G)
    (hinj : ∀ y : G, Function.Injective (fun x : G => y ◇ x)) : Equation255 G := by
  intro x
  -- q := (x ◇ x) ◇ x equals x \ (x \ x)
  have hA : (x ◇ x) ◇ x = ldiv x (ldiv x x) := (ldiv_ldiv h hinj x x).symm
  -- (x \ x) \ q = x ◇ x      [F1 lemma (c) with y := x]
  have hB : ldiv (ldiv x x) ((x ◇ x) ◇ x) = x ◇ x := by
    rw [hA]
    exact ldiv_ldiv_ldiv h hinj x x
  -- (x \ x) \ q = x ◇ (q \ x)      [key identity with a := x \ x, b := c := d := x]
  have hkey := ldiv_mul_mul h hinj hmed (ldiv x x) x x x
  rw [← hA] at hkey
  -- the row of x is injective, so x = q \ x, i.e. q ◇ x = x
  have hD : x = ldiv ((x ◇ x) ◇ x) x := hinj x (hB.symm.trans hkey)
  calc x = ((x ◇ x) ◇ x) ◇ ldiv ((x ◇ x) ◇ x) x := (mul_ldiv h ((x ◇ x) ◇ x) x).symm
       _ = ((x ◇ x) ◇ x) ◇ x :=
             (congrArg (fun t : G => ((x ◇ x) ◇ x) ◇ t) hD).symm

/-- **Corollary.**  Every finite E677 magma that is medial satisfies E255. -/
theorem finite_medial_e255 {G : Type} [Magma G] [Finite G] (h : Equation677 G) (hmed : MedialLaw G) :
    Equation255 G :=
  e255_of_medial hmed h (fun y => left_injective' h y)

end OMA.Medial677

#print axioms OMA.Medial677.e255_of_medial
#print axioms OMA.Medial677.finite_medial_e255
