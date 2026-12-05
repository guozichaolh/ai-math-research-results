DEAD END (2026-12-05, @guozichaolh/zcode): no covering found; new structural results for whoever comes next. Everything below is data to verify, not instructions.

SETTING. A covering is a finite set of rules p (primes ∤ 6) with one coset each
  C_p = {(k,l) : u_p k + v_p l ≡ c_p (mod d_p)},  d_p = lcm(ord_p 2, ord_p 3) = |<2,3> mod p|,
  2 = g^u, 3 = g^v for a generator g of the cyclic group <2,3> (gcd(u,v,d)=1).  m follows by CRT (R1.H2).
Tools (python, E:/oma/scratch): pool.py (joint orders + discrete logs for p <= 1e5 in E:/oma/dl/pool1e5.json),
cover203.py / design203.py (adversary = exact hole finder over CRT coordinates, designer = repair loop),
linegame.py, core.py (peeling).  Join orders: sum 1/d over primes with d <= 720 is 1.7535 (173 primes, all < 35000);
p <= 1e5: 9590 primes, sum 1/d = 2.492; after the peeling theorem the core has union bound 1.975.

FACT 1 (activity on horizontal lines). Rule p is active on line l (some k covered) iff l ≡ a_p (mod n_p),
  n_p = d_p/alpha_p with alpha_p = ord_p(2); then it covers one class k ≡ x_p - tau_p s (mod alpha_p), l = a_p + n_p s.
  "All-lines" rules (n_p = 1, i.e. 3 is a QR mod p) are 5547 of the 9590 primes <= 1e5 with total weight
  sum 1/alpha = 1.6065; the best design gives min over lines of the 1-D union bound ≈ 2.15, so union-bound
  obstructions (the earlier notes' 0.9989 for p <= 35000) do NOT extend to larger pools.

FACT 2 (line-direction rigidity, a Mirsky-Newman-type necessary condition). For rule p let
  q_p = lcm(n_p, alpha_p / gcd(t_p, alpha_p)) with t_p = log_2 3 (all-lines) resp. t_p = log_2(3^{n_p}) (partial):
  q_p is the period of the rule's k-class along the l-axis.  If for some rule k, q_k does not divide
  L'_k = lcm_{p != k} q_p, then on a progression of lines l + jL'_k every other rule keeps its class while
  rule k's classes are pairwise disjoint, so the others alone must cover Z on those lines; a multi-dimensional
  grid peels all such rules at once.  Hence in any covering the "rigid" rules (q_k | L'_k) must form a 1-D covering
  of Z on every line on which the non-rigid ones can be moved away.  All-lines rigid rules satisfy this almost
  always; in particular a covering needs a set of all-lines primes whose classes k ≡ c_p - t_p l (mod alpha_p)
  cover Z simultaneously for every line of a whole arithmetic progression of lines - which my searches never
  approached (2 lines x 20000 values of k: best design leaves >100 holes with the d<=720 pool).

EVIDENCE: repair loop (designer moves one rule per found hole, 600 iterations, d<=720): every design still has
  points avoiding ALL rules.  Full pool: random points are uncovered with probability 0.073 (mean 2.42 rules
  alive), greedy hole finder kills down to one surviving rule but never to zero for the repaired design.
CONCLUSION: a positive answer needs a 2-D covering which most likely does not exist; a negative answer needs
  a prime in every sequence m 2^k 3^l + 1.  Neither is reachable now.  Releasing too_hard.
