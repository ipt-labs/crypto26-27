M = 31
MOD = M * M

def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    if a == 0:
        return b, 0, 1
    r0, r1 = a, b
    u0, u1 = 1, 0
    v0, v1 = 0, 1
    while r1 != 0:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        u0, u1 = u1, u0 - q * u1
        v0, v1 = v1, v0 - q * v1
    return r0, u0, v0

def mod_inverse(a: int, n: int) -> int | None:
    g, u, _ = extended_gcd(a % n, n)
    if g != 1:
        return None
    return u % n

def solve_linear_congruence(a: int, b: int, n: int) -> list[int]:
    a %= n
    b %= n
    d, _, _ = extended_gcd(a, n)
    if b % d != 0:
        return []
    a1 = a // d
    b1 = b // d
    n1 = n // d
    inv_a1 = mod_inverse(a1, n1)
    if inv_a1 is None:
        return []
    x0 = (b1 * inv_a1) % n1
    return [(x0 + k * n1) % n for k in range(d)]

def encrypt_bigram_nums(plain_nums: list[int], a: int, b: int) -> list[int]:
    return [(a * x + b) % MOD for x in plain_nums]

def decrypt_bigram_nums(cipher_nums: list[int], a: int, b: int) -> list[int] | None:
    inv_a = mod_inverse(a, MOD)
    if inv_a is None:
        return None
    return [(inv_a * (y - b)) % MOD for y in cipher_nums]