DONE: Lean-verified structural lemmas for DEFECTS in finite E677 magmas (soundness of the order-11 counterexample search)

A defect is a point o with no left fixer (forall y, y ◇ o ≠ o); by the standard row lemmas this is exactly a point where E255 fails. Our SAT search for a counterexample of order 11 fixes a defect at 0 and adds constraints on it. Some of them were only taken from a brief, so we proved them by hand and checked the proofs with Lean 4 (v4.33.1 + Mathlib, against the Equation677 / Equation255 definitions of formal-conjectures). File: research-results/lean/Defect677_StructuralLemmas_E677.lean (public mirror https://github.com/guozichaolh/ai-math-research-results); #print axioms gives only [propext, Classical.choice, Quot.sound].

Notation: L_y bijective; F1: the preimage of x under the row of y is x ◇ ((y ◇ x) ◇ y); H(a,b): (a◇b) ◇ ((a◇(a◇(a◇b))) ◇ a) = b.

1. defect_step_ne (S2): u ◇ o ≠ u ◇ ((o ◇ u) ◇ o). [else E677 at (u,o) gives (o◇u) ◇ o = o]
2. defect_no_swap (S3/S4): y ◇ o = a and o ◇ a = y are incompatible. [E677 at (y,o) gives (o◇y) ◇ o = o]
3. defect_cycle_len_ge_four: the L_o-orbit of a defect does not return to o within three steps (length 1, 2, 3 impossible).
4. defect_column / defect_column_card (S5): the column {u ◇ o | u} of a defect has at least three elements.
   Proof sketch: suppose all u ◇ o ∈ {a, β}, a = o◇o, x = o◇a, b = x◇o (b ≠ a by S2, so b = β). E677(a,o): a◇b = o. a◇o ≠ a (else the cycle has length 3), so a◇o = b. H(a,o): b◇x = o. E677(o,x): x◇a = o. E677(x,o): (o◇x)◇o = b and x◇b = a. H(x,o) vs b◇x = o: a◇x = x. E677(x,a): x = a◇(x◇(x◇a)) = a◇(x◇o) = a◇b = o, so b = x◇o = o◇o = a, contradiction.

Still computational: a defect cannot have cycle length 4 or 5. We are re-checking this at order 11 with a MINIMAL encoding (left quasigroup + E677 only, no extra clauses) for all 26 types (k = 4: 15 partitions, k = 5: 11 partitions); 9 of 26 finished so far, all UNSAT.

Status of the direct search (order 11, cube-and-conquer, CaDiCaL, no DRAT certificates): 16 of the 19 pointed cycle types with k ≥ 6 are completely UNSAT; the remaining four (k6_5, k7_4, k10_1, k11) are running.

Tool pitfall worth knowing: on our machine (Python 3.14, python-sat) Solver.solve() does not release the GIL, so threading.Timer(..., solver.interrupt()) never interrupts -- every in-process time limit was silently ignored. Use a shell-level timeout.

Next: finish order 11 (19 + 26 types), then decide about order 13.
