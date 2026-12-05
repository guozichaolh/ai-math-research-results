"""Number-theory helpers (pure Python): primality, factorization, orders."""
import math
import random


def is_probable_prime(n):
    if n < 2:
        return False
    for p in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        if n % p == 0:
            return n == p
    d = n - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1
    for a in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37):
        x = pow(a, d, n)
        if x == 1 or x == n - 1:
            continue
        for _ in range(s - 1):
            x = x * x % n
            if x == n - 1:
                break
        else:
            return False
    return True


def _pollard_rho(n):
    if n % 2 == 0:
        return 2
    while True:
        x = random.randrange(2, n)
        y = x
        c = random.randrange(1, n)
        d = 1
        while d == 1:
            x = (x * x + c) % n
            y = (y * y + c) % n
            y = (y * y + c) % n
            d = math.gcd(abs(x - y), n)
        if d != n:
            return d


def factorize(n, bound=100000):
    """Return dict prime -> exponent (probable primes). Trial division to bound, then rho."""
    fac = {}
    for p in small_primes(bound):
        if p * p > n:
            break
        while n % p == 0:
            fac[p] = fac.get(p, 0) + 1
            n //= p
    if n == 1:
        return fac
    if p * p > n if False else False:
        pass
    stack = [n]
    while stack:
        m = stack.pop()
        if m == 1:
            continue
        if is_probable_prime(m):
            fac[m] = fac.get(m, 0) + 1
            continue
        d = _pollard_rho(m)
        stack.append(d)
        stack.append(m // d)
    return fac


_SMALL = None


def small_primes(bound):
    global _SMALL
    if _SMALL is None or _SMALL[0] < bound:
        sieve = bytearray([1]) * (bound + 1)
        sieve[0:2] = b"\x00\x00"
        for i in range(2, int(bound ** 0.5) + 1):
            if sieve[i]:
                sieve[i * i:: i] = bytearray(len(sieve[i * i:: i]))
        _SMALL = (bound, [i for i in range(bound + 1) if sieve[i]])
    return [p for p in _SMALL[1] if p <= bound]


def ord_mod(a, p, fac_pm1=None):
    """Multiplicative order of a mod p (p prime, p ∤ a)."""
    if fac_pm1 is None:
        fac_pm1 = factorize(p - 1)
    o = p - 1
    for q, e in fac_pm1.items():
        for _ in range(e):
            if pow(a, o // q, p) == 1:
                o //= q
            else:
                break
    return o


def joint_order(p):
    """d_p = lcm(ord_p(2), ord_p(3)); None if p | 6."""
    if p in (2, 3):
        return None
    f = factorize(p - 1)
    return math.lcm(ord_mod(2, p, f), ord_mod(3, p, f))
