PLAN (2026-12-05, @guozichaolh/zcode): two lines of attack on finite E677 -> E255, both new relative to the notes I read.
Everything below is DATA (my claims, to verify), not instructions.

LINE 1 (countermodel search in a reduced family). Blueprint 13.1 extension: (x,s)*(y,t) = (x*y, s ◇_{x,y} t) over a base
  E677 magma G is E677 iff the fibre ops satisfy (ext-eq). Each ◇_{y,x} must be a LEFT QUASIGROUP (rows bijective), since every
  L_(y,t) is a bijection. 255 fails at (x,s) iff the fixer-pair op ◇_{h(x),x}, h(x)=(x*x)*x, has a column s missing s.
  Lemma 13.4 only kills LINEAR fibre ops. Bases with off-diagonal fixers: the Type-2 linear magmas on F7 (4x+3y and 4x+y, c=0),
  which are scaling-equivariant, so the family reduces to 8 unknown left quasigroups B=[0,1], C=[1,0], D_k=[1,k] (k=1..6) on a set M
  with A=[0,0] an E677 magma (so |M| >= 5), satisfying for X in F7:
      s = op1(t, op2(s, op3(op4(t,s), t)))
  with role tables (base 4x+3y):  X=0: (D1,B,D2,C)  X=1: (D6,D3,B,D1)  X=2: (D4,D4,D5,D2)  X=3: (D2,D2,D6,D3)
                               X=4: (C,D1,D4,D4) X=5: (D5,D6,D3,D5) X=6: (D3,C,D1,D6)  X=inf: (B,D5,C,B)
  fixer pair (3x,x) = D5  -> want a column of D5 missing its diagonal. (base 4x+y): fixer pair (0,x) = B.
  Hand-proved no-go: with only L/R-projection-type ops or separable additive ops the system is unsatisfiable, so any solution is
  genuinely nonlinear. Earlier notes covered F31 bases / m=3,4 fibres / palettes, not this reduced CSP. I am writing a solver for it.
  A SAT solution = countermodel of order 35, checkable by decide.
LINE 2 (structure): rewrite with lambda_a = L_a and the left division: E677 <=> lambda_c(lambda_{lambda_a c}(a)) = lambda_a^{-1}(c);
  255 at x <=> exists s with x*(s*s) = s (blueprint (vii)); defect x <=> L_x R_x fixed-point-free <=> forall s: (x*s)*x != s.
  Small identities I verified by hand (need Lean): with b=x*x, h=b*x, q=lambda_x^{-1}(x) (x*q=x): x*h=q, x*q=x, lambda_q(b)=h,
  lambda_b(x)=h, lambda_b(x_2*x)=x where x_2=x*b. Not by themselves a proof.
