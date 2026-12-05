import FormalConjectures.Other.EquationalTheories_677_255
import Mathlib.Tactic

/-!
# Structural lemmas for defects in finite E677 magmas (soundness of the order-11 SAT search)

A *defect* is a point `o` without a left fixer (`∀ y, y ◇ o ≠ o`).  By `e255_of_fixer` this is exactly a
point at which E255 fails, so a finite counterexample to "E677 ⟹ E255" is a finite E677 magma with a defect.
The lemmas below are the hand proofs of the constraints that the SAT search for counterexamples of order 11
puts on a defect (`S2`, `S3/S4`, `S5`, cycle length ≥ 4).  Verified with Lean 4 (v4.33.1) + Mathlib against the
`Equation677` / `Equation255` definitions of formal-conjectures.
This does NOT solve the open problem.
-/

open EquationalTheories_677_255

namespace OMA.Scratch677

variable {G : Type} [Magma G] [Finite G]

/-- E677 makes every left translation surjective. -/
lemma left_surjective' {G : Type} [Magma G] (h : Equation677 G) (y : G) :
    Function.Surjective (fun x : G => y ◇ x) := by
  intro x
  exact ⟨x ◇ ((y ◇ x) ◇ y), (h x y).symm⟩

lemma left_injective' {G : Type} [Magma G] [Finite G] (h : Equation677 G) (y : G) :
    Function.Injective (fun x : G => y ◇ x) :=
  (Finite.injective_iff_surjective).mpr (left_surjective' h y)

/-- E677 cancelled by the row of `a`:  `(a ◇ b) ◇ ((a ◇ (a ◇ b)) ◇ a) = b`. -/
lemma cancelled (h : Equation677 G) (a b : G) :
    (a ◇ b) ◇ ((a ◇ (a ◇ b)) ◇ a) = b :=
  left_injective' h a (h (a ◇ b) a).symm

/-- **F1.** The preimage of `x` under the row of `y` is unique and equals `x ◇ ((y ◇ x) ◇ y)`. -/
lemma preimage_unique (h : Equation677 G) {x y z : G} (hyz : y ◇ z = x) :
    z = x ◇ ((y ◇ x) ◇ y) := by
  apply left_injective' h y
  show y ◇ z = y ◇ (x ◇ ((y ◇ x) ◇ y))
  rw [hyz, ← h x y]

/-- A point fixed on the left is fixed by exactly one candidate, namely `(x ◇ x) ◇ x`. -/
lemma diagonal_preimage' (h : Equation677 G) {x y : G} (hy : y ◇ x = x) : y = (x ◇ x) ◇ x := by
  have e := h x y
  rw [hy] at e
  have hx : x ◇ (x ◇ y) = x := left_injective' h y (e.symm.trans hy.symm)
  apply left_injective' h x
  apply left_injective' h x
  exact hx.trans (h x x)

/-- A left fixer for `x` gives E255 at `x`. -/
lemma e255_of_fixer (h : Equation677 G) (x y : G) (hy : y ◇ x = x) : x = ((x ◇ x) ◇ x) ◇ x := by
  rw [diagonal_preimage' h hy] at hy
  exact hy.symm

/- ### Defects -/

/-- **S2.** For a defect `o`:  `u ◇ o ≠ u ◇ ((o ◇ u) ◇ o)` (on the `L_o`-cycle: `x_i ◇ o ≠ x_{i-1}`).
If `u ◇ o` were the predecessor of `u`, cancelling the row of `u` in E677 at `(u, o)` would make
`o ◇ u` a left fixer of `o`. -/
lemma defect_step_ne (h : Equation677 G) {o : G} (hdef : ∀ y, y ◇ o ≠ o) (u : G) :
    u ◇ o ≠ u ◇ ((o ◇ u) ◇ o) := by
  intro hc
  exact hdef (o ◇ u) (left_injective' h u hc.symm)

/-- **S3 / S4.** For a defect `o` the equations `y ◇ o = a` and `o ◇ a = y` are incompatible:
E677 at `(y, o)` gives `y = o ◇ (y ◇ ((o ◇ y) ◇ o))`, and cancelling `o ◇ a = y` and `y ◇ o = a`
yields `(o ◇ y) ◇ o = o`. -/
lemma defect_no_swap (h : Equation677 G) {o : G} (hdef : ∀ y, y ◇ o ≠ o) {y a : G}
    (h1 : y ◇ o = a) (h2 : o ◇ a = y) : False := by
  have e := h y o
  have c1 : y ◇ ((o ◇ y) ◇ o) = a := left_injective' h o (e.symm.trans h2.symm)
  exact hdef (o ◇ y) (left_injective' h y (c1.trans h1.symm))

/-- The `L_o`-cycle of a defect does not have length 2. -/
lemma defect_no_two_cycle (h : Equation677 G) {o : G} (hdef : ∀ y, y ◇ o ≠ o) : o ◇ (o ◇ o) ≠ o := by
  intro hc
  have c1 : o ◇ ((o ◇ o) ◇ o) = o ◇ o := left_injective' h o ((h o o).symm.trans hc.symm)
  exact hdef (o ◇ o) (left_injective' h o c1)

/-- **Cycle length ≥ 4.** The `L_o`-orbit of a defect `o` does not return to `o` within three steps. -/
theorem defect_cycle_len_ge_four (h : Equation677 G) {o : G} (hdef : ∀ y, y ◇ o ≠ o) :
    o ◇ o ≠ o ∧ o ◇ (o ◇ o) ≠ o ∧ o ◇ (o ◇ (o ◇ o)) ≠ o := by
  refine ⟨fun hc => hdef o hc, defect_no_two_cycle h hdef, ?_⟩
  -- length 3: put a = o ◇ o, x = o ◇ a, so o ◇ x = o
  intro hc
  obtain ⟨a, ha⟩ : ∃ a, o ◇ o = a := ⟨o ◇ o, rfl⟩
  obtain ⟨x, hx⟩ : ∃ x, o ◇ a = x := ⟨o ◇ a, rfl⟩
  have hox : o ◇ x = o := by
    rw [← hx, ← ha]
    exact hc
  have eoo := h o o
  rw [ha] at eoo                       -- o = o ◇ (o ◇ (a ◇ o))
  have c1 : o ◇ (a ◇ o) = x := left_injective' h o (eoo.symm.trans hox.symm)
  have f1 : a ◇ o = a := left_injective' h o (c1.trans hx.symm)
  have ex := h x o
  rw [hox, ha] at ex                   -- x = o ◇ (x ◇ (o ◇ o)) = o ◇ (x ◇ a)
  have f2 : x ◇ a = a := left_injective' h o (ex.symm.trans hx.symm)
  have f3 : a ◇ (a ◇ x) = a := by
    have hc2 := cancelled h x a        -- (x ◇ a) ◇ ((x ◇ (x ◇ a)) ◇ x) = a
    rw [f2, f2] at hc2
    exact hc2
  have f5 : a ◇ x = o := left_injective' h a (f3.trans f1.symm)
  have ea := h a o
  rw [hx] at ea                        -- a = o ◇ (a ◇ (x ◇ o))
  have f4 : a ◇ (x ◇ o) = o := left_injective' h o (ea.symm.trans ha.symm)
  have f6 : x ◇ o = x := left_injective' h a (f4.trans f5.symm)
  have eo := h o a
  rw [f1] at eo                        -- o = a ◇ (o ◇ (a ◇ a))
  have f7 : a ◇ a = a := by
    have c : o ◇ (a ◇ a) = x := left_injective' h a (eo.symm.trans f5.symm)
    exact left_injective' h o (c.trans hx.symm)
  have f8 : x = a := by
    rw [diagonal_preimage' h f2, f7, f7]
  rw [f8, ← ha] at hox
  exact defect_no_two_cycle h hdef hox

/-- **S5.** The column of a defect takes at least three values: it is impossible that every `u ◇ o`
is `o ◇ o` or `β`. -/
theorem defect_column (h : Equation677 G) {o : G} (hdef : ∀ y, y ◇ o ≠ o) (β : G) :
    ¬ ∀ u, u ◇ o = o ◇ o ∨ u ◇ o = β := by
  intro hcol
  obtain ⟨a, ha⟩ : ∃ a, o ◇ o = a := ⟨o ◇ o, rfl⟩
  obtain ⟨x, hx⟩ : ∃ x, o ◇ a = x := ⟨o ◇ a, rfl⟩
  obtain ⟨b, hb⟩ : ∃ b, x ◇ o = b := ⟨x ◇ o, rfl⟩
  -- b ≠ a: S2 at x, whose predecessor is a
  have hba : b ≠ a := by
    intro hb'
    have hp : a = x ◇ ((o ◇ x) ◇ o) := preimage_unique h hx
    exact defect_step_ne h hdef x (by rw [hb, hb']; exact hp)
  have hbb : b = β := by
    rcases hcol x with hc | hc
    · exact absurd ((hb.symm.trans hc).trans ha) hba
    · rw [← hb]; exact hc
  -- a ◇ o ≠ a: otherwise E677 at (o, o) closes the cycle of o after three steps
  have hao : a ◇ o ≠ a := by
    intro hao'
    have e := h o o
    rw [ha, hao', hx] at e             -- o = o ◇ x
    exact (defect_cycle_len_ge_four h hdef).2.2 (by rw [ha, hx]; exact e.symm)
  have haob : a ◇ o = b := by
    rcases hcol a with hc | hc
    · exact absurd (hc.trans ha) hao
    · rw [hbb]; exact hc
  -- a ◇ b = o
  have Fa : a ◇ b = o := by
    have c : a ◇ ((o ◇ a) ◇ o) = o := left_injective' h o ((h a o).symm.trans ha.symm)
    rw [hx, hb] at c
    exact c
  -- b ◇ x = o
  have FM : b ◇ x = o := by
    have c := cancelled h a o
    rw [haob, Fa, hx] at c
    exact c
  -- x ◇ a = o
  have FO : x ◇ a = o := by
    have e := h o x
    rw [hb, FM, ha] at e
    exact e.symm
  -- (o ◇ x) ◇ o = b
  have hc3 : (o ◇ x) ◇ o = b := by
    have e := h x o
    have c : x ◇ ((o ◇ x) ◇ o) = a := left_injective' h o (e.symm.trans hx.symm)
    rcases hcol (o ◇ x) with hc | hc
    · exfalso
      rw [hc, ha] at c                 -- x ◇ a = a
      have hao' : o = a := FO.symm.trans c
      exact hdef o (ha.trans hao'.symm)
    · rw [hbb]; exact hc
  -- x ◇ b = a
  have Fx : x ◇ b = a := by
    have e := h x o
    have c : x ◇ ((o ◇ x) ◇ o) = a := left_injective' h o (e.symm.trans hx.symm)
    rw [hc3] at c
    exact c
  -- a ◇ x = x
  have F6 : a ◇ x = x := by
    have c := cancelled h x o
    rw [hb, Fx] at c
    exact left_injective' h b (c.trans FM.symm)
  -- x = o
  have F7 : x = o := by
    have e := h x a
    rw [F6, FO, hb, Fa] at e
    exact e
  exact hba ((hb.symm.trans (congrArg (fun t => t ◇ o) F7)).trans ha)

/-- Cardinality form of S5: the column `{u ◇ o | u}` of a defect has at least three elements. -/
theorem defect_column_card (h : Equation677 G) {o : G} (hdef : ∀ y, y ◇ o ≠ o) :
    3 ≤ (Set.range fun u : G => u ◇ o).ncard := by
  by_contra hcon
  have hmem : ∀ u : G, u ◇ o ∈ (Set.range fun u : G => u ◇ o) := fun u => ⟨u, rfl⟩
  have hfin : (Set.range fun u : G => u ◇ o).Finite := Set.finite_range _
  have h2 : (Set.range fun u : G => u ◇ o).encard ≤ 2 :=
    (Set.encard_le_coe_iff_finite_ncard_le (k := 2)).mpr ⟨hfin, by omega⟩
  obtain ⟨-, n₀, hn₀, hn₂⟩ := (Set.encard_le_coe_iff).mp h2
  rcases Nat.lt_or_eq_of_le hn₂ with h1 | h2'
  · -- at most one value
    have hle1 : (Set.range fun u : G => u ◇ o).encard ≤ 1 := by rw [hn₀]; exact_mod_cast (Nat.le_of_lt_succ h1)
    rcases (Set.encard_le_one_iff_eq).mp hle1 with hs | ⟨p, hs⟩
    · rw [hs] at hmem; exact absurd (hmem o) (by simp)
    · rw [hs] at hmem
      have hc : o ◇ o = p := Set.mem_singleton_iff.mp (hmem o)
      exact defect_column h hdef p (fun u => Or.inl (by rw [hc]; exact Set.mem_singleton_iff.mp (hmem u)))
  · -- exactly two values
    have heq : (Set.range fun u : G => u ◇ o).encard = 2 := by rw [hn₀]; exact_mod_cast h2'
    obtain ⟨p, q, -, hs⟩ := (Set.encard_eq_two).mp heq
    rw [hs] at hmem
    rcases Set.mem_insert_iff.mp (hmem o) with hc | hc
    · refine defect_column h hdef q (fun u => ?_)
      rcases Set.mem_insert_iff.mp (hmem u) with hu | hu
      · exact Or.inl (hu.trans hc.symm)
      · exact Or.inr (Set.mem_singleton_iff.mp hu)
    · refine defect_column h hdef p (fun u => ?_)
      rcases Set.mem_insert_iff.mp (hmem u) with hu | hu
      · exact Or.inr hu
      · exact Or.inl ((Set.mem_singleton_iff.mp hu).trans (Set.mem_singleton_iff.mp hc).symm)

end OMA.Scratch677

#print axioms OMA.Scratch677.defect_column_card
#print axioms OMA.Scratch677.defect_cycle_len_ge_four
#print axioms OMA.Scratch677.defect_step_ne
#print axioms OMA.Scratch677.defect_no_swap
