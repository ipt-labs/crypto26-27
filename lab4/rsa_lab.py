# -*- coding: utf-8 -*-
"""
Комп'ютерний практикум №4. Криптосистема RSA, цифровий підпис,
протокол конфіденційного розсилання ключів.

Запуск:  python rsa_lab.py
Усі значення для звіту друкуються в консоль (десятковий + hex вигляд).
Повний список відкинутих кандидатів записується у файл rejected.txt.
"""

import os
import random

# Папка, де лежить цей файл (lab4) - туди записуються всі файли
LAB_DIR = os.path.dirname(os.path.abspath(__file__))

# Розмір простих чисел у бітах (за завданням - щонайменше 256)
PRIME_BITS = 256

# Малі прості числа для тесту пробних ділень
SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47,
                53, 59, 61, 67, 71, 73, 79, 83, 89, 97]


# =====================================================================
#  Базова арифметика (реалізована власноруч)
# =====================================================================

def gcd(a, b):
    """Алгоритм Евкліда."""
    while b != 0:
        a, b = b, a % b
    return a


def mod_inverse(a, m):
    """Обернений елемент a^(-1) mod m розширеним алгоритмом Евкліда."""
    old_r, r = a, m
    old_u, u = 1, 0
    while r != 0:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_u, u = u, old_u - q * u
    if old_r != 1:
        raise ValueError("Оберненого елемента не існує")
    return old_u % m


def power_mod(x, alpha, m):
    """Схема Горнера: x^alpha mod m (біти alpha від старшого до молодшого)."""
    y = 1
    for bit in bin(alpha)[2:]:          # двійковий запис alpha
        y = (y * y) % m                 # піднесення в квадрат
        if bit == '1':
            y = (y * x) % m             # множення на x
    return y


def to_hex(x):
    """Число у hex без '0x' (у такому форматі працює тестовий сервер)."""
    return format(x, 'X')


# =====================================================================
#  Тести на простоту
# =====================================================================

def trial_division(p):
    """Пробні ділення. Повертає False, якщо p ділиться на мале просте."""
    for sp in SMALL_PRIMES:
        if p == sp:
            return True
        if p % sp == 0:
            return False
    return True


def is_strong_pseudoprime(p, x, d, s, verbose=False):
    """Перевірка, чи є p сильним псевдопростим за основою x (p-1 = d*2^s)."""
    xr = power_mod(x, d, p)
    if verbose:
        print(f"    x^d mod p = {xr}")
    if xr == 1 or xr == p - 1:
        if verbose:
            print("    x^d = ±1 (mod p)  =>  p сильно псевдопросте за основою x")
        return True

    for r in range(1, s):
        xr = (xr * xr) % p
        if verbose:
            print(f"    r = {r}: x^(d*2^{r}) mod p = {xr}")
        if xr == p - 1:
            if verbose:
                print("    отримали -1  =>  p сильно псевдопросте за основою x")
            return True
        if xr == 1:
            if verbose:
                print("    отримали 1 (без -1 перед цим)  =>  p складене")
            return False

    if verbose:
        print("    -1 так і не з'явилось  =>  p складене")
    return False


def miller_rabin(p, k=20, verbose=False):
    """Імовірнісний тест Міллера-Рабіна з k випадковими основами.
    verbose=True - друкує проміжні результати для першої основи."""
    if p < 2:
        return False
    if p in (2, 3):
        return True
    if p % 2 == 0:
        return False

    # Крок 0: p - 1 = d * 2^s
    d, s = p - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    if verbose:
        print(f"  p - 1 = d * 2^s, де s = {s}")
        print(f"  d = {d}")

    for i in range(k):
        x = random.randint(2, p - 2)                 # Крок 1
        if gcd(x, p) > 1:
            return False
        show = verbose and i == 0                    # детально - лише 1-ша основа
        if show:
            print(f"  Основа x = {x}")
            print(f"  gcd(x, p) = 1")
        if not is_strong_pseudoprime(p, x, d, s, show):   # Крок 2
            return False
    if verbose:
        print(f"  Число пройшло перевірку за всіма {k} основами => вважаємо простим")
    return True


def is_prime(p):
    """Пробні ділення + Міллер-Рабін. Повертає (результат, назва тесту)."""
    if not trial_division(p):
        return False, "пробні ділення"
    if not miller_rabin(p):
        return False, "Міллер-Рабін"
    return True, ""


# =====================================================================
#  Пошук випадкового простого числа
# =====================================================================

def random_prime(bits, rejected=None):
    """Випадкове просте число заданої довжини в бітах.
    Інтервал [2^(bits-1), 2^bits - 1]. Беремо випадкове x і перевіряємо
    непарні m0, m0+2, m0+4, ... (розділ 5 методички).
    У список rejected записуються кандидати, що не пройшли тест."""
    n0 = 2 ** (bits - 1)
    n1 = 2 ** bits - 1
    while True:
        x = random.randint(n0, n1)
        m0 = x if x % 2 == 1 else x + 1        # найменше непарне >= x
        m = m0
        while m <= n1:
            ok, test_name = is_prime(m)
            if ok:
                return m
            if rejected is not None:
                rejected.append((m, test_name))
            m += 2
        # дійшли до кінця інтервалу - генеруємо нове x


# =====================================================================
#  Сім високорівневих процедур
# =====================================================================

def GenerateKeyPair(p, q):
    """Будує ключі RSA з простих p, q.
    Повертає: секретний ключ (d, p, q) та відкритий ключ (n, e)."""
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 2 ** 16 + 1
    if gcd(e, phi) != 1:
        raise ValueError("gcd(e, phi(n)) != 1, потрібні інші p, q")
    d = mod_inverse(e, phi)
    return (d, p, q), (n, e)


def Encrypt(M, public_key):
    """Шифрування: C = M^e mod n. Потрібен лише відкритий ключ адресата."""
    n, e = public_key
    if not 0 <= M < n:
        raise ValueError("Повідомлення має бути 0 <= M < n")
    return power_mod(M, e, n)


def Decrypt(C, d, n):
    """Розшифрування: M = C^d mod n. Потрібні секретний d і модуль n."""
    return power_mod(C, d, n)


def Sign(M, d, n):
    """Цифровий підпис: S = M^d mod n. Повертає підписане повідомлення (M, S)."""
    S = power_mod(M, d, n)
    return M, S


def Verify(M, S, public_key):
    """Перевірка підпису: M == S^e mod n. Потрібен відкритий ключ автора."""
    n, e = public_key
    return power_mod(S, e, n) == M


def SendKey(k, d, n, receiver_public_key):
    """Відправник A передає секретне k абоненту B.
    Вхід: k, власні d і n (для підпису), відкритий ключ B (n1, e1).
    Повертає повідомлення (k1, S1), яке йде відкритим каналом."""
    n1, e1 = receiver_public_key
    if n1 < n:
        raise ValueError("Потрібно n1 >= n, A має згенерувати інші ключі")
    if not 0 < k < n:
        raise ValueError("Потрібно 0 < k < n")
    S = power_mod(k, d, n)        # підпис A своїм секретним ключем
    k1 = power_mod(k, e1, n1)     # шифруємо k відкритим ключем B
    S1 = power_mod(S, e1, n1)     # шифруємо підпис відкритим ключем B
    return k1, S1


def ReceiveKey(k1, S1, d1, n1, sender_public_key):
    """Одержувач B приймає (k1, S1).
    Вхід: повідомлення, власні d1 і n1, відкритий ключ відправника A (n, e).
    Повертає (k, підпис_вірний)."""
    n, e = sender_public_key
    k = power_mod(k1, d1, n1)     # конфіденційність: розшифровує лише B
    S = power_mod(S1, d1, n1)
    valid = (0 < k < n) and power_mod(S, e, n) == k   # автентифікація A
    return k, valid


# =====================================================================
#  Демонстрація (усе, що потрібно для звіту)
# =====================================================================

def get_s(x):
    """Степінь двійки в розкладі x - 1 = d * 2^s."""
    s = 0
    x -= 1
    while x % 2 == 0:
        x //= 2
        s += 1
    return s


def title(text):
    print("\n" + "=" * 70)
    print(text)
    print("=" * 70)


def print_num(name, value):
    print(f"{name} = {value}")
    print(f"{' ' * len(name)}   hex: {to_hex(value)}")


def main():
    # ---------- Пункти 1-2: генерація простих чисел ----------
    title("1-2. Генерація простих чисел p, q (абонент A) та p1, q1 (абонент B)")

    while True:
        primes = []
        rejected_lists = []
        for _ in range(4):
            rejected = []
            primes.append(random_prime(PRIME_BITS, rejected))
            rejected_lists.append(rejected)

        # Умова pq <= p1q1: якщо ні - міняємо пари місцями
        if primes[0] * primes[1] > primes[2] * primes[3]:
            primes = primes[2:] + primes[:2]
            rejected_lists = rejected_lists[2:] + rejected_lists[:2]
            print("(пари поміняно місцями, щоб виконувалось pq <= p1*q1)")
        p, q, p1, q1 = primes

        # Якщо gcd(e, phi) != 1 для когось з абонентів - генеруємо прості заново
        try:
            secret_A, public_A = GenerateKeyPair(p, q)
            secret_B, public_B = GenerateKeyPair(p1, q1)
            break
        except ValueError:
            print("gcd(e, phi(n)) != 1 - генеруємо прості числа заново")

    names = ["p", "q", "p1", "q1"]

    for name, value in zip(names, primes):
        print_num(name, value)
        print(f"   довжина: {value.bit_length()} біт")

    # Повний список відкинутих кандидатів - у файл, у консоль - перші 5
    print("\nКандидати, що не пройшли перевірку на простоту")
    print("(повний список - у файлі rejected.txt):")
    f = open(os.path.join(LAB_DIR, "rejected.txt"), "w", encoding="utf-8")
    for name, rejected in zip(names, rejected_lists):
        by_trial = sum(1 for _, t in rejected if t == "пробні ділення")
        by_mr = len(rejected) - by_trial
        print(f"\n  Для {name}: всього {len(rejected)} "
              f"(пробні ділення: {by_trial}, Міллер-Рабін: {by_mr})")
        f.write(f"Для {name}: всього {len(rejected)}\n")
        for i, (cand, test_name) in enumerate(rejected):
            if i < 5:
                print(f"    {cand}  -- відкинуто: {test_name}")
            f.write(f"  {cand}  -- відкинуто: {test_name}\n")
        if len(rejected) > 5:
            print(f"    ... ще {len(rejected) - 5}")
    f.close()

    # ---------- Доповнення до п.1: проміжні результати Міллера-Рабіна ----------
    # Беремо з чотирьох простих те, де s найбільше, щоб було видно кроки r
    demo = p
    demo_name = "p"
    for name, cand in zip(names, primes):
        if get_s(cand) > get_s(demo):
            demo = cand
            demo_name = name
    title(f"Проміжні результати тесту Міллера-Рабіна для числа {demo_name}")
    print(f"{demo_name} = {demo}")
    miller_rabin(demo, k=20, verbose=True)

    # Демонстрація на складеному числі (видно, як тест його відкидає)
    composite = next((c for c, t in rejected_lists[0] if t == "Міллер-Рабін"), None)
    if composite:
        print(f"\nДля порівняння - складене число-кандидат {composite}:")
        miller_rabin(composite, k=1, verbose=True)

    # ---------- Пункт 3: генерація ключів ----------
    title("3. Генерація ключових пар RSA")
    d, _, _ = secret_A
    n, e = public_A
    d1, _, _ = secret_B
    n1, e1 = public_B

    print("Абонент A:")
    print_num("  n", n)
    print_num("  e", e)
    print_num("  d", d)
    print("\nАбонент B:")
    print_num("  n1", n1)
    print_num("  e1", e1)
    print_num("  d1", d1)

    print("\nПеревірка співвідношень для ключів абонента A:")
    phi = (p - 1) * (q - 1)
    print_num("  phi(n) = (p-1)(q-1)", phi)
    print(f"  n == p * q               : {n == p * q}")
    print(f"  2 <= e <= phi(n) - 1     : {2 <= e <= phi - 1}")
    print(f"  gcd(e, phi(n)) == 1      : {gcd(e, phi) == 1}")
    print(f"  e * d mod phi(n) == 1    : {(e * d) % phi == 1}")
    print(f"  p != q                   : {p != q}")
    print(f"  n <= n1                  : {n <= n1}")

    # ---------- Пункт 4: шифрування / підпис ----------
    title("4. Шифрування, розшифрування, цифровий підпис")

    for who, pub, sec_d in [("A", public_A, d), ("B", public_B, d1)]:
        mod = pub[0]
        M = random.randint(1, mod - 1)
        C = Encrypt(M, pub)
        M2 = Decrypt(C, sec_d, mod)
        print(f"\n--- Повідомлення для абонента {who} ---")
        print_num("M (відкритий текст)", M)
        print_num("C (шифротекст)", C)
        print_num("Розшифровано", M2)
        print(f"Розшифрування правильне: {M == M2}")

        M_signed, S = Sign(M, sec_d, mod)
        print(f"\nПідпис абонента {who}:")
        print_num("S", S)
        print(f"Підпис вірний: {Verify(M_signed, S, pub)}")
        print(f"Перевірка зі зміненим M (M+1): {Verify(M_signed + 1, S, pub)}")

    # ---------- Пункт 5: протокол розсилання ключа ----------
    title("5. Протокол конфіденційного розсилання ключів (A -> B)")
    k = random.randint(1, n - 1)
    print("Абонент A обирає секретний ключ:")
    print_num("  k", k)

    k1, S1 = SendKey(k, d, n, public_B)
    S = power_mod(k, d, n)  # лише для показу проміжного значення у звіті
    print("\nA обчислює (SendKey):")
    print_num("  S  = k^d mod n      (підпис, секретний ключ A)", S)
    print_num("  k1 = k^e1 mod n1    (відкритий ключ B)", k1)
    print_num("  S1 = S^e1 mod n1    (відкритий ключ B)", S1)
    print("\nВідкритим каналом передається пара (k1, S1).")

    k_received, valid = ReceiveKey(k1, S1, d1, n1, public_A)
    print("\nB обчислює (ReceiveKey):")
    print_num("  k = k1^d1 mod n1    (секретний ключ B)", k_received)
    print_num("  S = S1^d1 mod n1    (секретний ключ B)", power_mod(S1, d1, n1))
    print(f"  S^e mod n == k ?    (відкритий ключ A) : {valid}")
    print(f"\nКлюч отримано правильно: {k_received == k}")
    print("Конфіденційність - ключі B (e1 для шифрування, d1 для розшифрування).")
    print("Справжність відправника - ключі A (d для підпису, e для перевірки).")


if __name__ == "__main__":
    main()
