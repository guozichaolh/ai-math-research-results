"""Equational reasoning experiments with pyprover (pure Python resolution + paramodulation).
Language: f = the magma operation, g = left division (y \\ x), o = a constant (the candidate defect).
  E677        forall x y.  x = f(y, f(x, f(f(y,x), y)))
  LQ          f(y, g(y,x)) = x  and  g(y, f(y,x)) = x            (rows are bijections -- true in every FINITE E677 magma)
  defect      forall y. f(y,o) != o
Usage: python eqprover_test.py <test> [timeout]      run under a shell timeout
"""
import sys, time
sys.path.insert(0, "E:/oma/pylibs_ext")
from pyprover import parse, prove

timo = float(sys.argv[2]) if len(sys.argv) > 2 else 60
E = parse("∀x. ∀y. x = f(y, f(x, f(f(y,x), y)))")
LQ1 = parse("∀x. ∀y. f(y, g(y,x)) = x")
LQ2 = parse("∀x. ∀y. g(y, f(y,x)) = x")
D = parse("∀y. f(y,o) ≠ o")
P = lambda t: "f(o,%s)" % t
orb = lambda k: P(P(P(*[P("o")] * (k - 3) if k >= 3 else "o")))   # P^k(o) as a string, built below instead


def pk(k):
    s = "o"
    for _ in range(k):
        s = "f(o," + s + ")"
    return s


tests = {
    # F1 from E677 + LQ:  g(y,x) = f(x, f(f(y,x), y))   (known, must be provable)
    "F1": ([E, LQ1, LQ2], parse("∀x. ∀y. g(y,x) = f(x, f(f(y,x), y))")),
    # fixer uniqueness:  f(y,x) = x  ->  y = f(f(x,x),x)   (known, must be provable)
    "fixer": ([E, LQ1, LQ2], parse("∀x. ∀y. f(y,x) = x → y = f(f(x,x),x)")),
    # k = 1, 2, 3: a defect whose P-orbit returns after k steps  (known: impossible)
    "k1": ([E, LQ1, LQ2, D, parse(pk(1) + " = o")], parse("⊥")),
    "k2": ([E, LQ1, LQ2, D, parse(pk(2) + " = o")], parse("⊥")),
    "k3": ([E, LQ1, LQ2, D, parse(pk(3) + " = o")], parse("⊥")),
    # k = 4, 5: only SAT evidence so far
    "k4": ([E, LQ1, LQ2, D, parse(pk(4) + " = o")], parse("⊥")),
    "k5": ([E, LQ1, LQ2, D, parse(pk(5) + " = o")], parse("⊥")),
    # S2:  f(u, f(f(o,u), o)) != f(u,o)
    "S2": ([E, LQ1, LQ2, D], parse("∀u. f(u, f(f(o,u),o)) ≠ f(u,o)")),
    # control: without the defect, P(o) = o is consistent
    "ctl": ([E, LQ1, LQ2, parse(pk(1) + " = o")], parse("⊥")),
}
# extra hand-proved lemmas as axioms (S3/S4: no "swap"; S5: the column of o has at least 3 values, via a Skolem function h)
S34 = parse("∀y. ∀a. ¬(f(y,o) = a ∧ f(o,a) = y)")
S5 = parse("∀a. ∀b. f(h(a,b),o) ≠ a ∧ f(h(a,b),o) ≠ b")
FIX = parse("∀x. ∀y. f(y,x) = x → y = f(f(x,x),x)")
for kk in (4, 5):
    base = [E, LQ1, LQ2, D, parse(pk(kk) + " = o")]
    tests["k%d_s5" % kk] = (base + [S5], parse("⊥"))
    tests["k%d_s34" % kk] = (base + [S34], parse("⊥"))
    tests["k%d_all" % kk] = (base + [S5, S34, FIX], parse("⊥"))
    tests["k%d_all_min" % kk] = (base + [S5, S34, FIX, parse(pk(kk - 1) + " ≠ o"), parse(pk(kk - 2) + " ≠ o"), parse(pk(kk - 3) + " ≠ o")], parse("⊥"))
# unconditional questions (no finiteness available to the prover: only E677 + bijective rows)
LQ = [E, LQ1, LQ2]
E255 = parse("∀x. f(f(f(x,x),x),x) = x")
TC = parse("∀a. ∀b. ∀c. ∀d. ∀e. f(d, g(e, f(b, g(c,a)))) = f(b, g(c, f(d, g(e,a))))")      # L_y L_z^-1 L_u L_v^-1 = L_u L_v^-1 L_y L_z^-1
MED = parse("∀a. ∀b. ∀c. ∀d. f(f(a,b), f(c,d)) = f(f(a,c), f(b,d))")
tests.update({
    "e255": (LQ, E255),                       # E677 + bijective rows => E255, without finiteness?
    "tc": (LQ, TC),
    "tc_e255": (LQ + [TC], E255),
    "tc_medial": (LQ + [TC], MED),
    "med_e255": (LQ + [MED], E255),           # Theorem A (finite E677 => medial) would reduce 8.1 to this
    "def_tc": (LQ + [D], parse("⊥")),         # a defect at all, no cycle condition
})
givens, concl = tests[sys.argv[1]]
t0 = time.time()
try:
    r = prove(givens, concl, timeout=timo)
    out = "%s: %s  [%.1fs]" % (sys.argv[1], r.status, time.time() - t0)
    reason = getattr(r, "reason", None)
    if reason:
        out += "  (%s)" % str(reason)[:200]
    if r.status == "proved" and len(sys.argv) > 3 and sys.argv[3] == "show":
        out += "\n" + str(r)[:8000]
except Exception as ex:
    out = "%s: EXC %r [%.1fs]" % (sys.argv[1], ex, time.time() - t0)
print(out, flush=True)
