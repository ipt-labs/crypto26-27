import random
from pathlib import Path

from common import GenerateKeyPair, generate_two_pairs, gcd, mod_pow, save_keys


def main() -> None:
    random.seed(8)
    p, q, p1, q1 = generate_two_pairs(bits=256)

    public_a, private_a = GenerateKeyPair(p, q)
    public_b, private_b = GenerateKeyPair(p1, q1)

    n, e = public_a
    d, _, _ = private_a
    n1, e1 = public_b
    d1, _, _ = private_b
    phi = (p - 1) * (q - 1)
    phi1 = (p1 - 1) * (q1 - 1)

    print("ЗАВДАННЯ 3. ГЕНЕРАЦІЯ КЛЮЧОВИХ ПАР RSA")
    print()
    print("Основні параметри абонента A:")
    print("p =", p)
    print("q =", q)
    print("n = p * q =", n)
    print("phi(n) = (p - 1)(q - 1) =", phi)
    print("e =", e)
    print("d =", d)
    print()
    print("Відкритий ключ A (n, e):", public_a)
    print("Секретний ключ A (d, p, q):", private_a)
    print()
    print("Відкритий ключ B (n1, e1):", public_b)
    print("Секретний ключ B (d1, p1, q1):", private_b)
    print()
    print("Довжини модулів:")
    print("  n:", n.bit_length(), "біт")
    print("  n1:", n1.bit_length(), "біт")
    print()
    print("Перевірка співвідношень для A:")
    print("  p != q:", p != q)
    print("  n = p * q:", n == p * q)
    print("  2 <= e <= phi(n) - 1:", 2 <= e <= phi - 1)
    print("  gcd(e, phi(n)) = 1:", gcd(e, phi) == 1)
    print("  e * d mod phi(n) = 1:", e * d % phi == 1)

    test_message = random.randrange(2, n)
    restored = mod_pow(mod_pow(test_message, e, n), d, n)
    print("  (M^e)^d mod n = M для M =", test_message, ":", restored == test_message)
    print()
    print("Перевірка співвідношень для B:")
    print("  p1 != q1:", p1 != q1)
    print("  n1 = p1 * q1:", n1 == p1 * q1)
    print("  gcd(e1, phi(n1)) = 1:", gcd(e1, phi1) == 1)
    print("  e1 * d1 mod phi(n1) = 1:", e1 * d1 % phi1 == 1)
    print()
    print("Перевірка порядку модулів:")
    print("  n <= n1:", n <= n1)
    print()

    filename = Path(__file__).resolve().with_name("keys.txt")
    save_keys(filename, public_a, private_a, public_b, private_b)
    print("Ключі збережено в:", filename.name)


if __name__ == "__main__":
    main()
