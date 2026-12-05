PLAN: Erdos203 reduces (R1.H2 already proved) to a pure combinatorial question: does a finite set of primes p (p ∤ 6) and cosets C_p = {(k,l) ∈ Z^2 : 2^k 3^l ≡ -m^{-1} mod p} cover Z^2 ?

Structure I will use (verify everything yourself):
- G_p = <2,3> mod p is cyclic of order d_p = lcm(ord_p(2), ord_p(3)). Every class is a primitive lattice coset
  C_p = {(k,l) : u_p k + v_p l ≡ c_p (mod d_p)} with 2 = g^u, 3 = g^v for a generator g of G_p. gcd(u,v,d)=1.
- Union bound: sum_p 1/d_p >= 1 is necessary. With d_p <= 720 the total is 1.7535 and ALL such primes are < 35000
  (so earlier pools already contain every small-joint-order prime). Core for p <= 10^5 has union bound 1.97.
- Peeling theorem (2-D, general): let D = lcm d_p. For every prime r | D, at least r primes must attain the maximal
  r-adic valuation of d_p; otherwise fix a fibre (k,l) mod D/r: those primes cut at most one line each in the
  (Z/r)^2 fibre, the others are all-or-nothing, so a fibre point avoids them. Iterating gives the core.
  In particular p=257 (v2=8 alone), 769 (v2=7 alone), 641, 487 (v3=5 alone), 163/811..., 251, 151, 1201, 601
  (v5 = 3,2) are peeled: no covering can rely on them.
- Horizontal-line necessary condition: for every l the classes active on the line must form a 1-D covering of Z in k
  with moduli alpha_p = ord_p(2). "All-lines" primes are exactly those with 3 a QR mod p (ord_p(3) | ord_p(2));
  their sum of 1/alpha is about 1.06 only, with forced overlaps > 0.15, so every line needs partial primes
  (7: 1/3 on half the lines, 17: 1/8 on half, 31: 1/5 on 1/6, 73: 1/9 on 1/4, 127: 1/7 on 1/18, 41, 89, 257, 241, 43...).
  The class of prime p on line l is k ≡ c_p - t_p l (mod alpha_p) with t_p = log_2 3, so the same c_p must make
  every line a 1-D covering at once.

Plan: build an exact hole finder (CSP over the CRT coordinates (k,l) mod r^{a_r}, with signature branching and
propagation) and a design optimiser (change c_p to cover found holes), to decide how close a covering can get
and whether a full 2-D covering exists. A covering gives m by CRT (m ≡ -g^{-c_p} mod p), Lean-checkable by
decide on the period. A clean impossibility proof for all pools would NOT settle the Lean statement (non-covering m).
