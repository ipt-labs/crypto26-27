import random

# ==========================================================
# 1. БАЗОВА АРИФМЕТИКА (власна реалізація)
# ==========================================================

SMALL_PRIMES = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53,
    59, 61, 67, 71, 73, 79, 83, 89, 97, 101, 103, 107, 109, 113,
    127, 131, 137, 139, 149, 151, 157, 163, 167, 173, 179, 181, 191,
    193, 197, 199, 211, 223, 227, 229, 233, 239, 241, 251
]

def mod_exp(base: int, exp: int, mod: int) -> int:
    """Швидке піднесення до степеня за модулем (схема Горнера)."""
    result = 1
    base %= mod
    while exp > 0:
        if exp & 1:
            result = (result * base) % mod
        base = (base * base) % mod
        exp >>= 1
    return result

def gcd(a: int, b: int) -> int:
    """Алгоритм Евкліда для знаходження НСД."""
    while b:
        a, b = b, a % b
    return a

def extended_gcd(a: int, b: int):
    """Розширений алгоритм Евкліда: повертає (g, x, y) такі, що a*x + b*y = g."""
    if a == 0:
        return b, 0, 1
    g, x1, y1 = extended_gcd(b % a, a)
    x = y1 - (b // a) * x1
    y = x1
    return g, x, y

def mod_inverse(e: int, phi: int) -> int:
    """Знаходження оберненого елемента d: (e * d) mod phi == 1."""
    g, x, _ = extended_gcd(e, phi)
    if g != 1:
        raise ValueError("Оберненого елемента не існує")
    return x % phi


# ==========================================================
# 2. ТЕСТ МІЛЛЕРА-РАБІНА ТА ГЕНЕРАЦІЯ ПРОСТИХ ЧИСЕЛ
# ==========================================================

def miller_rabin_test(p: int, k: int = 20, record_trace: bool = False):
    """
    Перевірка числа p на простоту:
    1) пробні ділення на малі прості числа;
    2) імовірнісний тест Міллера-Рабіна для k випадкових основ.
    Повертає (is_prime, reason, trace).
    """
    if p < 2:
        return False, "p < 2", None
    if p in SMALL_PRIMES:
        return True, "мале просте", None

    # Попередні пробні ділення
    for sp in SMALL_PRIMES:
        if p % sp == 0:
            return False, f"ділиться на {sp}", None

    # Розклад p - 1 = d * 2^s
    d = p - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    trace = None
    for i in range(k):
        x = random.randrange(2, p - 1)
        g = gcd(x, p)
        if g > 1:
            return False, f"gcd({x}, p) = {g}", None

        x_d = mod_exp(x, d, p)
        steps = []
        is_strong_pseudoprime = False

        if x_d == 1 or x_d == p - 1:
            is_strong_pseudoprime = True
        else:
            x_r = x_d
            for r in range(1, s):
                x_r = (x_r * x_r) % p
                steps.append((r, x_r))
                if x_r == p - 1:
                    is_strong_pseudoprime = True
                    break
                if x_r == 1:
                    break

        if record_trace and i == 0:
            trace = {
                "p": p,
                "s": s,
                "d": d,
                "base_x": x,
                "x_pow_d_mod_p": x_d,
                "steps": steps,
                "passed": is_strong_pseudoprime
            }

        if not is_strong_pseudoprime:
            return False, f"не пройшло тест Міллера-Рабіна (основа x={x})", trace

    return True, "просте", trace

def generate_prime(bits: int = 256, max_rejected_log: int = 5):
    """
    Генерує випадкове просте число заданої бітової довжини.
    Повертає (prime, rejected_candidates, trace).
    """
    n0 = 1 << (bits - 1)
    n1 = (1 << bits) - 1
    rejected = []

    while True:
        candidate = random.randint(n0, n1)
        if candidate % 2 == 0:
            candidate += 1
        if candidate > n1:
            candidate -= 2

        while candidate <= n1:
            is_p, reason, trace = miller_rabin_test(candidate, k=20, record_trace=True)
            if is_p:
                return candidate, rejected, trace
            if len(rejected) < max_rejected_log:
                rejected.append((candidate, reason))
            candidate += 2


# ==========================================================
# 3. СІМ ВИСОКОРІВНЕВИХ ПРОЦЕДУР RSA
# ==========================================================

def GenerateKeyPair(bits: int = 256):
    """
    Генерує ключову пару RSA.
    Повертає (pub_key, priv_key, info), де:
      pub_key  = (e, n)
      priv_key = (d, p, q)
    """
    p, rej_p, trace_p = generate_prime(bits)
    q, rej_q, trace_q = generate_prime(bits)
    while q == p:
        q, rej_q, trace_q = generate_prime(bits)

    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537  # 2^16 + 1
    if gcd(e, phi) != 1:
        e = random.randrange(3, phi - 1, 2)
        while gcd(e, phi) != 1:
            e = random.randrange(3, phi - 1, 2)

    d = mod_inverse(e, phi)

    pub_key = (e, n)
    priv_key = (d, p, q)
    info = {
        "phi": phi,
        "rejected_p": rej_p,
        "rejected_q": rej_q,
        "trace_p": trace_p
    }
    return pub_key, priv_key, info

def Encrypt(M: int, pub_key: tuple) -> int:
    """Шифрування повідомлення M на відкритому ключі (e, n)."""
    e, n = pub_key
    if not (0 <= M < n):
        raise ValueError("Повідомлення M має бути в межах [0, n - 1]")
    return mod_exp(M, e, n)

def Decrypt(C: int, priv_key: tuple) -> int:
    """Розшифрування шифротексту C на секретному ключі (d, p, q)."""
    d, p, q = priv_key
    n = p * q
    if not (0 <= C < n):
        raise ValueError("Шифротекст C має бути в межах [0, n - 1]")
    return mod_exp(C, d, n)

def Sign(M: int, priv_key: tuple) -> int:
    """Створення цифрового підпису S для повідомлення M на секретному ключі (d, p, q)."""
    d, p, q = priv_key
    n = p * q
    if not (0 <= M < n):
        raise ValueError("Повідомлення M має бути в межах [0, n - 1]")
    return mod_exp(M, d, n)

def Verify(M: int, S: int, pub_key: tuple) -> bool:
    """Перевірка цифрового підпису S для повідомлення M на відкритому ключі (e, n)."""
    e, n = pub_key
    return mod_exp(S, e, n) == (M % n)

def SendKey(k: int, sender_priv: tuple, receiver_pub: tuple):
    """
    Відправник A готує повідомлення (k1, S1) для отримувача B:
      S  = Sign(k, sender_priv)
      k1 = Encrypt(k, receiver_pub)
      S1 = Encrypt(S, receiver_pub)
    """
    S = Sign(k, sender_priv)
    k1 = Encrypt(k, receiver_pub)
    S1 = Encrypt(S, receiver_pub)
    return k1, S1, S

def ReceiveKey(k1: int, S1: int, receiver_priv: tuple, sender_pub: tuple):
    """
    Отримувач B розшифровує (k1, S1) своїм секретним ключем
    і перевіряє підпис відкритим ключем відправника A.
    """
    k = Decrypt(k1, receiver_priv)
    S = Decrypt(S1, receiver_priv)
    is_valid = Verify(k, S, sender_pub)
    return k, S, is_valid


# ==========================================================
# 4. ДОПОМІЖНИЙ ВИВІД ДЛЯ ЗВІТУ
# ==========================================================

def h(x: int) -> str:
    """Переведення числа у HEX для тестового веб-сервісу."""
    return hex(x)[2:].upper()

def main():
    BITS = 256
    print("=== ГЕНЕРАЦІЯ КЛЮЧІВ RSA (A та B, n <= n1) ===")
    pub_A, priv_A, info_A = GenerateKeyPair(BITS)
    pub_B, priv_B, info_B = GenerateKeyPair(BITS)

    # Гарантуємо умову n <= n1 (pq <= p1q1)
    if pub_A[1] > pub_B[1]:
        pub_A, pub_B = pub_B, pub_A
        priv_A, priv_B = priv_B, priv_A
        info_A, info_B = info_B, info_A

    e_A, n_A = pub_A
    d_A, p_A, q_A = priv_A
    e_B, n_B = pub_B
    d_B, p_B, q_B = priv_B

    print("\n--- Абонент A ---")
    print(f"p  = {p_A}\n   HEX: {h(p_A)}")
    print(f"q  = {q_A}\n   HEX: {h(q_A)}")
    print(f"n  = {n_A}\n   HEX: {h(n_A)}")
    print(f"e  = {e_A} (HEX: {h(e_A)})")
    print(f"d  = {d_A}\n   HEX: {h(d_A)}")

    print("\n--- Абонент B ---")
    print(f"p1 = {p_B}\n   HEX: {h(p_B)}")
    print(f"q1 = {q_B}\n   HEX: {h(q_B)}")
    print(f"n1 = {n_B}\n   HEX: {h(n_B)}")
    print(f"e1 = {e_B} (HEX: {h(e_B)})")
    print(f"d1 = {d_B}\n   HEX: {h(d_B)}")

    print(f"\nПеревірка умови n <= n1: {n_A <= n_B}")

    print("\n=== ВІДСІЯНІ КАНДИДАТИ (приклад для p абонента A) ===")
    if info_A["rejected_p"]:
        for cand, reason in info_A["rejected_p"]:
            print(f"  {cand} -> {reason}")
    else:
        print("  Перший же кандидат виявився простим.")

    print("\n=== ПРОМІЖНІ РЕЗУЛЬТАТИ ТЕСТУ МІЛЛЕРА-РАБІНА (для p абонента A) ===")
    tr = info_A["trace_p"]
    if tr:
        print(f"p = {tr['p']}")
        print(f"Розклад p - 1 = d * 2^s:  s = {tr['s']}, d = {tr['d']}")
        print(f"Основа x = {tr['base_x']}")
        print(f"x^d mod p = {tr['x_pow_d_mod_p']}")
        for r, xr in tr["steps"]:
            print(f"  r = {r}: x_r = {xr}")
        print(f"Результат для цієї основи: {'ПРОЙШЛО' if tr['passed'] else 'НЕ ПРОЙШЛО'}")

    print("\n=== ПЕРЕВІРКА СПІВВІДНОШЕНЬ RSA (для A) ===")
    phi_A = info_A["phi"]
    print(f"phi(n) = (p-1)(q-1) = {phi_A}")
    print(f"gcd(e, phi(n)) = {gcd(e_A, phi_A)}")
    print(f"(e * d) mod phi(n) = {(e_A * d_A) % phi_A}")

    print("\n=== ШИФРУВАННЯ, РОЗШИФРУВАННЯ ТА ЦИФРОВИЙ ПІДПИС ===")
    M = random.randrange(2, n_A - 1)
    print(f"Відкрите повідомлення M = {M}\n   HEX: {h(M)}")

    # Для A
    C_A = Encrypt(M, pub_A)
    M_dec_A = Decrypt(C_A, priv_A)
    S_A = Sign(M, priv_A)
    ver_A = Verify(M, S_A, pub_A)
    print(f"\n[A] C = {C_A}\n    HEX: {h(C_A)}")
    print(f"[A] Розшифровано коректно: {M_dec_A == M}")
    print(f"[A] Підпис S = {S_A}\n    HEX: {h(S_A)}")
    print(f"[A] Підпис вірний: {ver_A}")

    # Для B
    C_B = Encrypt(M, pub_B)
    M_dec_B = Decrypt(C_B, priv_B)
    S_B = Sign(M, priv_B)
    ver_B = Verify(M, S_B, pub_B)
    print(f"\n[B] C = {C_B}\n    HEX: {h(C_B)}")
    print(f"[B] Розшифровано коректно: {M_dec_B == M}")
    print(f"[B] Підпис S = {S_B}\n    HEX: {h(S_B)}")
    print(f"[B] Підпис вірний: {ver_B}")

    print("\n=== ПРОТОКОЛ КОНФІДЕНЦІЙНОГО РОЗСИЛАННЯ КЛЮЧІВ (A -> B) ===")
    k = random.randrange(2, n_A - 1)
    k1, S1, S_orig = SendKey(k, priv_A, pub_B)
    k_rec, S_rec, auth_ok = ReceiveKey(k1, S1, priv_B, pub_A)

    print(f"Початковий ключ k  = {k}")
    print(f"Підпис A (S=k^d)   = {S_orig}")
    print(f"Передано k1=k^e1   = {k1}")
    print(f"Передано S1=S^e1   = {S1}")
    print(f"Отримано B (k_rec) = {k_rec}")
    print(f"Отримано B (S_rec) = {S_rec}")
    print(f"Ключі збігаються (k_rec == k): {k_rec == k}")
    print(f"Підпис відправника підтверджено (S_rec^e mod n == k_rec): {auth_ok}")

if __name__ == "__main__":
    main()