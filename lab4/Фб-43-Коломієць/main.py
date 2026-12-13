import math
import random

# Малі прості числа для швидкого тесту пробних ділень (відсіює ~90% складених кандидатів)
SMALL_PRIMES = [
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
    73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151,
    157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233,
    239, 241, 251, 257, 263, 269, 271, 277, 281, 283, 293, 307, 311, 313, 317,
    331, 337, 347, 349, 353, 359, 367, 373, 379, 383, 389, 397, 401, 409, 419,
    421, 431, 433, 439, 443, 449, 457, 461, 463, 467, 479, 487, 491, 499
]


# Швидке піднесення до степеня за модулем (схема Горнера): обчислює x^a mod m
def mod_pow(x: int, a: int, m: int) -> int:
    result = 1
    base = x % m
    exp = a
    while exp > 0:
        if exp & 1:
            result = (result * base) % m
        base = (base * base) % m
        exp >>= 1
    return result


# Розширений алгоритм Евкліда: повертає (НСД, u, v), де a*u + b*v = НСД(a, b)
def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    if b == 0:
        return a, 1, 0
    g, x1, y1 = extended_gcd(b, a % b)
    return g, y1, x1 - (a // b) * y1


# Пошук оберненого елемента a^(-1) за модулем m
def mod_inverse(a: int, m: int) -> int:
    g, x, _ = extended_gcd(a % m, m)
    if g != 1:
        raise ValueError("Обернений елемент не існує (НСД != 1)")
    return x % m


# Тест пробних ділень: перевіряємо, чи ділиться кандидат на малі прості числа
def passes_trial_division(p: int) -> bool:
    for sp in SMALL_PRIMES:
        if p == sp:
            return True
        if p % sp == 0:
            return False
    return True


# Імовірнісний тест Міллера-Рабіна (із збереженням проміжних кроків для однієї основи)
def miller_rabin_test(p: int, k: int = 20, trace_one_base: bool = False) -> tuple[bool, dict | None]:
    if p < 2 or p % 2 == 0:
        return (p == 2), None

    # Розкладаємо p - 1 = d * 2^s, де d — непарне число
    d = p - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    trace_info = None

    for round_idx in range(k):
        x = random.randrange(2, p - 1)
        if math.gcd(x, p) > 1:
            return False, None

        # Крок 2.1: обчислюємо x_0 = x^d mod p
        x_cur = mod_pow(x, d, p)
        steps = [x_cur]
        passed = (x_cur == 1 or x_cur == p - 1)

        # Крок 2.2: послідовно підносимо до квадрата за модулем p
        if not passed:
            for _ in range(1, s):
                x_cur = mod_pow(x_cur, 2, p)
                steps.append(x_cur)
                if x_cur == p - 1:
                    passed = True
                    break
                if x_cur == 1:
                    return False, None

        if not passed:
            return False, None

        if trace_one_base and round_idx == 0:
            trace_info = {
                "p": p,
                "d": d,
                "s": s,
                "base_x": x,
                "steps": steps,
            }

    return True, trace_info


# Пошук випадкового простого числа заданої бітової довжини (щонайменше 256 біт)
def generate_prime(bits: int = 256, k: int = 20) -> tuple[int, list[tuple[int, str]], dict]:
    n0 = 1 << (bits - 1)
    n1 = (1 << bits) - 1
    rejected_candidates = []

    while True:
        x = random.randint(n0, n1)
        m0 = x if x % 2 == 1 else x + 1
        max_steps = (n1 - m0) // 2

        for i in range(max_steps + 1):
            candidate = m0 + 2 * i
            if not passes_trial_division(candidate):
                rejected_candidates.append((candidate, "не пройшло тест пробних ділень"))
                continue

            is_prime, trace = miller_rabin_test(candidate, k=k, trace_one_base=True)
            if is_prime:
                return candidate, rejected_candidates, trace
            rejected_candidates.append((candidate, "не пройшло тест Міллера-Рабіна"))


# 1. Процедура генерації ключової пари RSA: повертає відкритий (e, n) та секретний (d, p, q) ключі
def GenerateKeyPair(bits: int = 256, e: int = 65537) -> dict:
    while True:
        p, rej_p, trace_p = generate_prime(bits)
        q, rej_q, trace_q = generate_prime(bits)
        if p == q:
            continue
        n = p * q
        phi = (p - 1) * (q - 1)
        if math.gcd(e, phi) == 1:
            d = mod_inverse(e, phi)
            return {
                "public_key": (e, n),
                "secret_key": (d, p, q),
                "p": p,
                "q": q,
                "n": n,
                "phi": phi,
                "e": e,
                "d": d,
                "rejected_p": rej_p,
                "rejected_q": rej_q,
                "trace_p": trace_p,
            }


# 2. Процедура шифрування: приймає ТІЛЬКИ повідомлення M та відкритий ключ адресата (e, n)
def Encrypt(message: int, public_key: tuple[int, int]) -> int:
    e, n = public_key
    if not (0 <= message < n):
        raise ValueError("Повідомлення M повинно задовольняти умову 0 <= M < n")
    return mod_pow(message, e, n)


# 3. Процедура розшифрування: приймає ТІЛЬКИ криптограму C та секретний ключ власника (d, n)
def Decrypt(ciphertext: int, private_key: tuple[int, int]) -> int:
    d, n = private_key
    if not (0 <= ciphertext < n):
        raise ValueError("Криптограма C повинна задовольняти умову 0 <= C < n")
    return mod_pow(ciphertext, d, n)


# 4. Процедура створення цифрового підпису: приймає повідомлення M та секретний ключ відправника (d, n)
def Sign(message: int, private_key: tuple[int, int]) -> int:
    d, n = private_key
    if not (0 <= message < n):
        raise ValueError("Повідомлення M повинно задовольняти умову 0 <= M < n")
    return mod_pow(message, d, n)


# 5. Процедура перевірки цифрового підпису: приймає M, підпис S та відкритий ключ відправника (e, n)
def Verify(message: int, signature: int, public_key: tuple[int, int]) -> bool:
    e, n = public_key
    if not (0 <= message < n and 0 <= signature < n):
        return False
    return mod_pow(signature, e, n) == message


# 6. Протокол розсилання ключів (відправник А): формує (k1, S1)
def SendKey(
    k: int,
    sender_private_key: tuple[int, int],
    receiver_public_key: tuple[int, int],
) -> tuple[int, int, int]:
    d, n = sender_private_key
    e1, n1 = receiver_public_key
    if n > n1:
        raise ValueError("Порушено умову протоколу: має виконуватись n <= n1")
    if not (0 < k < n):
        raise ValueError("Секретний ключ k повинен задовольняти умову 0 < k < n")

    # Підписуємо k секретним ключем відправника, потім шифруємо k і S відкритим ключем отримувача
    s = mod_pow(k, d, n)
    k1 = mod_pow(k, e1, n1)
    s1 = mod_pow(s, e1, n1)
    return k1, s1, s


# 7. Протокол розсилання ключів (отримувач В): розшифровує k та перевіряє автентичність відправника
def ReceiveKey(
    packet: tuple[int, int],
    receiver_private_key: tuple[int, int],
    sender_public_key: tuple[int, int],
) -> tuple[int, int, bool]:
    k1, s1 = packet
    d1, n1 = receiver_private_key
    e, n = sender_public_key

    # Розшифровуємо k і S секретним ключем отримувача В
    k = mod_pow(k1, d1, n1)
    s = mod_pow(s1, d1, n1)
    # Перевіряємо справжність відправника А за допомогою його відкритого ключа (e, n)
    is_authentic = (0 < k < n) and (mod_pow(s, e, n) == k)
    return k, s, is_authentic


def to_hex(val: int) -> str:
    return hex(val)[2:].upper()


def main() -> None:
    random.seed(43)

    # Генеруємо ключі для абонентів А і В так, щоб виконувалась умова n <= n1
    while True:
        alice = GenerateKeyPair(bits=256)
        bob = GenerateKeyPair(bits=256)
        if alice["n"] <= bob["n"]:
            break

    pub_a = alice["public_key"]                 # (e, n)
    priv_a = (alice["d"], alice["n"])           # (d, n)
    pub_b = bob["public_key"]                   # (e1, n1)
    priv_b = (bob["d"], bob["n"])               # (d1, n1)

    print("=== 1. Генерація простих чисел та тест Міллера-Рабіна ===")
    print(f"p  (256 біт) = {alice['p']}")
    print(f"q  (256 біт) = {alice['q']}")
    print(f"p1 (256 біт) = {bob['p']}")
    print(f"q1 (256 біт) = {bob['q']}")
    print(f"\nВідкинуто кандидатів при пошуку p: {len(alice['rejected_p'])}")
    for cand, reason in alice["rejected_p"][:3]:
        print(f"  приклад відкинутого кандидата: {cand} ({reason})")

    tr = alice["trace_p"]
    print(f"\nПроміжні результати тесту Міллера-Рабіна для p (основа x = {tr['base_x']}):")
    print(f"  p - 1 = d * 2^s, де s = {tr['s']}, d = {tr['d']}")
    print(f"  x_0 = x^d mod p = {tr['steps'][0]}")
    for r_idx, val in enumerate(tr["steps"][1:], start=1):
        print(f"  x_{r_idx} = x_{r_idx - 1}^2 mod p = {val}")

    print("\n=== 2. Параметри RSA та перевірка співвідношень (Абонент А) ===")
    print(f"n      = {alice['n']}")
    print(f"phi(n) = {alice['phi']}")
    print(f"e      = {alice['e']}")
    print(f"d      = {alice['d']}")
    print(f"n1 (Абонент В) = {bob['n']}")
    print(f"d1 (Абонент В) = {bob['d']}")
    print(f"Перевірка n <= n1:                 {alice['n'] <= bob['n']}")
    print(f"Перевірка НСД(e, phi(n)) == 1:     {math.gcd(alice['e'], alice['phi']) == 1}")
    print(f"Перевірка (e * d) mod phi(n) == 1: {(alice['e'] * alice['d']) % alice['phi'] == 1}")

    print("\n=== 3. Шифрування, розшифрування та цифровий підпис ===")
    m_a = random.randrange(2, alice["n"])
    c_a = Encrypt(m_a, pub_a)
    dec_a = Decrypt(c_a, priv_a)
    sig_a = Sign(m_a, priv_a)
    ver_a = Verify(m_a, sig_a, pub_a)
    print(f"Абонент А: M = {m_a}")
    print(f"           C = {c_a}")
    print(f"           Розшифровано M' = {dec_a} (збігається: {m_a == dec_a})")
    print(f"           Підпис S = {sig_a} (підпис вірний: {ver_a})")

    m_b = random.randrange(2, bob["n"])
    c_b = Encrypt(m_b, pub_b)
    dec_b = Decrypt(c_b, priv_b)
    sig_b = Sign(m_b, priv_b)
    ver_b = Verify(m_b, sig_b, pub_b)
    print(f"\nАбонент В: M1 = {m_b}")
    print(f"           C1 = {c_b}")
    print(f"           Розшифровано M1' = {dec_b} (збігається: {m_b == dec_b})")
    print(f"           Підпис S1 = {sig_b} (підпис вірний: {ver_b})")

    print("\n=== 4. Протокол конфіденційного розсилання ключів (А -> В) ===")
    secret_k = random.randrange(2, alice["n"])
    k1, s1, s_orig = SendKey(secret_k, priv_a, pub_b)
    rec_k, rec_s, auth_ok = ReceiveKey((k1, s1), priv_b, pub_a)
    print(f"Вихідний секретний ключ k:  {secret_k}")
    print(f"Підпис відправника S:       {s_orig}")
    print(f"Передано по каналу k1:      {k1}")
    print(f"Передано по каналу S1:      {s1}")
    print(f"Отримано ключ k':           {rec_k} (збігається: {secret_k == rec_k})")
    print(f"Розшифрований підпис S':    {rec_s}")
    print(f"Автентифікація відправника: {auth_ok}")

    print("\n=== 5. Значення у форматі HEX для перевірки на веб-сервісі ===")
    print(f"Modulus n (HEX):  {to_hex(alice['n'])}")
    print(f"Public e  (HEX):  {to_hex(alice['e'])}")
    print(f"Private d (HEX):  {to_hex(alice['d'])}")
    print(f"Message M (HEX):  {to_hex(m_a)}")
    print(f"Cipher  C (HEX):  {to_hex(c_a)}")
    print(f"Sign    S (HEX):  {to_hex(sig_a)}")


if __name__ == "__main__":
    main()

n_srv = int("8D119E4949B2CE706E1553DD387CC6FFC877A3B92895848DA68B09069CDC386B313EEC4A87DF5EA74E7AE20E7F311CBEF84E4FFA629AB8D5DB03FAD90F38CAA7", 16)
e_srv = int("10001", 16)
m_test = int("52F4F57D1E52546CA73D09B4184A7ACCEE3C9FB420A2DBA5978B8FEAB75CEF256B7C40A5B0C99BD832FED8BF47975DA9723633B857971401FBB0421E2A3B629A", 16)

c_for_srv = Encrypt(m_test, (e_srv, n_srv))
print(hex(c_for_srv)[2:].upper())