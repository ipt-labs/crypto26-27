import json
import random
from lab41 import gcd, find_prime_bits
from lab42 import generate_rsa_primes_for_ab


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    """
    Розширений алгоритм Евкліда (ітеративна реалізація).
    Повертає (g, x, y), де g = gcd(a, b) і a*x + b*y = g.
    """
    old_r, r = a, b
    old_s, s = 1, 0
    old_t, t = 0, 1

    while r != 0:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_s, s = s, old_s - quotient * s
        old_t, t = t, old_t - quotient * t

    return old_r, old_s, old_t


def mod_inverse(e: int, phi: int) -> int:
    """Знаходить обернений елемент d до e за модулем phi: e*d ≡ 1 (mod phi)."""
    g, x, _ = extended_gcd(e, phi)
    if g != 1:
        raise ValueError("Оберненого елемента не існує: gcd(e, phi) != 1.")
    return x % phi


def GenerateKeyPair(
    p: int | None = None,
    q: int | None = None,
    bits: int = 256,
    k: int = 40,
    e: int = 65537,
    use_random_e: bool = False,
) -> tuple[tuple[int, int], tuple[int, int, int]]:
    """
    Генерує ключову пару RSA.
    Якщо p і q не передані, генерує їх автоматично заданої бітової довжини.
    Повертає: (public_key, private_key), де:
      public_key  = (n, e)
      private_key = (d, p, q)
    """
    if p is None or q is None:
        p, _ = find_prime_bits(bits=bits, k=k, collect_trace=False)
        while True:
            q, _ = find_prime_bits(bits=bits, k=k, collect_trace=False)
            if q != p:
                break

    if p == q:
        raise ValueError("Прості числа p і q повинні бути різними.")

    n = p * q
    phi = (p - 1) * (q - 1)

    if use_random_e or not (2 <= e <= phi - 1 and gcd(e, phi) == 1):
        while True:
            candidate_e = random.randrange(3, phi, 2)
            if gcd(candidate_e, phi) == 1:
                e = candidate_e
                break

    d = mod_inverse(e, phi)

    public_key = (n, e)
    private_key = (d, p, q)
    return public_key, private_key


def verify_rsa_parameters(
    public_key: tuple[int, int],
    private_key: tuple[int, int, int],
) -> dict:
    """Перевіряє виконання математичних співвідношень для коректності пари ключів RSA."""
    n, e = public_key
    d, p, q = private_key
    phi = (p - 1) * (q - 1)

    checks = {
        "p != q": p != q,
        "n == p * q": n == p * q,
        "2 <= e <= phi(n) - 1": 2 <= e <= phi - 1,
        "gcd(e, phi(n)) == 1": gcd(e, phi) == 1,
        "2 <= d <= phi(n) - 1": 2 <= d <= phi - 1,
        "(e * d) mod phi(n) == 1": (e * d) % phi == 1,
    }
    return {
        "n": n,
        "phi": phi,
        "e": e,
        "d": d,
        "checks": checks,
        "all_valid": all(checks.values()),
    }


def save_keys_to_json(filepath: str, pub_a: tuple[int, int], priv_a: tuple[int, int, int], pub_b: tuple[int, int], priv_b: tuple[int, int, int]) -> None:
    """Зберігає ключі абонентів A і B у JSON-файл у шістнадцятковому форматі."""
    data = {
        "A": {
            "public_key": {"n": hex(pub_a[0])[2:], "e": hex(pub_a[1])[2:]},
            "private_key": {"d": hex(priv_a[0])[2:], "p": hex(priv_a[1])[2:], "q": hex(priv_a[2])[2:]},
        },
        "B": {
            "public_key": {"n": hex(pub_b[0])[2:], "e": hex(pub_b[1])[2:]},
            "private_key": {"d": hex(priv_b[0])[2:], "p": hex(priv_b[1])[2:], "q": hex(priv_b[2])[2:]},
        },
    }
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)


def load_keys_from_json(filepath: str) -> dict:
    """Завантажує ключі абонентів A і B із JSON-файлу."""
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    def parse_party(party_dict: dict) -> tuple[tuple[int, int], tuple[int, int, int]]:
        pub = (int(party_dict["public_key"]["n"], 16), int(party_dict["public_key"]["e"], 16))
        priv = (
            int(party_dict["private_key"]["d"], 16),
            int(party_dict["private_key"]["p"], 16),
            int(party_dict["private_key"]["q"], 16),
        )
        return pub, priv

    pub_a, priv_a = parse_party(data["A"])
    pub_b, priv_b = parse_party(data["B"])
    return {"A": (pub_a, priv_a), "B": (pub_b, priv_b)}


if __name__ == "__main__":
    # 1. Генеруємо дві пари простих чисел >= 256 біт із умовою pq <= p1q1
    primes_data = generate_rsa_primes_for_ab(bits=256, k=40)
    p, q = primes_data["A"]["p"], primes_data["A"]["q"]
    p1, q1 = primes_data["B"]["p1"], primes_data["B"]["q1"]

    # 2. Будуємо ключові пари RSA для абонентів A і B
    pub_a, priv_a = GenerateKeyPair(p=p, q=q, e=65537)
    pub_b, priv_b = GenerateKeyPair(p=p1, q=q1, e=65537)

    # 3. Зберігаємо ключі у файл для використання на наступних етапах
    keys_file = "rsa_keys.json"
    save_keys_to_json(keys_file, pub_a, priv_a, pub_b, priv_b)

    n, e = pub_a
    d, _, _ = priv_a
    n1, e1 = pub_b
    d1, _, _ = priv_b

    print("=== Ключова пара абонента A ===")
    print(f"p (hex) = {hex(p)[2:]}")
    print(f"q (hex) = {hex(q)[2:]}")
    print(f"n (hex, {n.bit_length()} біт) = {hex(n)[2:]}")
    print(f"e (dec / hex) = {e} / {hex(e)[2:]}")
    print(f"d (hex) = {hex(d)[2:]}")

    print("\n=== Ключова пара абонента B ===")
    print(f"p1 (hex) = {hex(p1)[2:]}")
    print(f"q1 (hex) = {hex(q1)[2:]}")
    print(f"n1 (hex, {n1.bit_length()} біт) = {hex(n1)[2:]}")
    print(f"e1 (dec / hex) = {e1} / {hex(e1)[2:]}")
    print(f"d1 (hex) = {hex(d1)[2:]}")

    print(f"\nУмова n <= n1 (pq <= p1q1): {n <= n1}")

    # 4. Перевірка співвідношень RSA для абонента A (для звіту)
    report_a = verify_rsa_parameters(pub_a, priv_a)
    print("\n=== Перевірка співвідношень RSA для абонента A ===")
    print(f"phi(n) (hex) = {hex(report_a['phi'])[2:]}")
    for cond_name, passed in report_a["checks"].items():
        print(f"  {cond_name}: {passed}")
    print(f"Усі умови виконано: {report_a['all_valid']}")
    print(f"\nКлючі збережено у файл '{keys_file}' (у форматі hex без префікса 0x).")