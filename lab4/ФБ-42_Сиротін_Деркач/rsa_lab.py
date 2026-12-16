"""Комп'ютерний практикум: RSA, цифровий підпис, протокол розсилання ключів.
Усі алгоритми (перевірка простоти, піднесення до степеня, Евклід) - власні."""
import random
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SMALL_PRIMES = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47, 53, 59, 61, 67, 71,
                73, 79, 83, 89, 97, 101, 103, 107, 109, 113, 127, 131, 137, 139, 149, 151,
                157, 163, 167, 173, 179, 181, 191, 193, 197, 199, 211, 223, 227, 229, 233,
                239, 241, 251]

REJECTED = []  # журнал відкинутих кандидатів: (число, причина)


# ---------- Базова арифметика ----------
def mod_pow(x, a, m):
    """Піднесення x^a mod m за схемою Горнера (біти a від старшого до молодшого)."""
    y = 1
    for bit in bin(a)[2:]:
        y = (y * y) % m
        if bit == '1':
            y = (y * x) % m
    return y


def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y


def gcd(a, b):
    while b:
        a, b = b, a % b
    return a


def mod_inv(a, m):
    g, x, _ = egcd(a % m, m)
    if g != 1:
        raise ValueError("Оберненого елемента не існує")
    return x % m


# ---------- Тести на простоту ----------
def trial_division(n):
    """Повертає дільник, якщо знайдено, інакше None."""
    for p in SMALL_PRIMES:
        if n == p:
            return None
        if n % p == 0:
            return p
    return None


def miller_rabin_base(n, x, trace=None):
    """Один раунд Міллера-Рабіна за основою x. True - n сильно псевдопросте за x."""
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    if trace is not None:
        trace.append(f"n-1 = d*2^s, d = {d}, s = {s}")
        trace.append(f"основа x = {x}")
    xr = mod_pow(x, d, n)
    if trace is not None:
        trace.append(f"x^d mod n = {xr}")
    if xr == 1 or xr == n - 1:
        if trace is not None:
            trace.append("x^d = ±1 -> сильно псевдопросте")
        return True
    for r in range(1, s):
        xr = (xr * xr) % n
        if trace is not None:
            trace.append(f"r={r}: x_r = {xr}")
        if xr == n - 1:
            if trace is not None:
                trace.append("x_r = -1 -> сильно псевдопросте")
            return True
        if xr == 1:
            return False
    return False


def miller_rabin(n, k=20, trace=None):
    if n < 2:
        return False
    if n in SMALL_PRIMES:
        return True
    for it in range(k):
        x = random.randrange(2, n - 1)
        if gcd(x, n) > 1:
            return False
        if not miller_rabin_base(n, x, trace if it == 0 else None):
            return False
    return True


def is_prime(n, k=20, trace=None):
    div = trial_division(n)
    if div is not None:
        REJECTED.append((n, f"пробні ділення: ділиться на {div}"))
        return False
    if not miller_rabin(n, k, trace):
        REJECTED.append((n, "тест Міллера-Рабіна"))
        return False
    return True


def gen_prime(bits, k=20, trace=None):
    """Випадкове просте число довжини рівно bits біт."""
    while True:
        c = random.getrandbits(bits) | (1 << (bits - 1)) | 1
        t = [] if trace is not None else None
        if is_prime(c, k, t):
            if trace is not None:
                trace.extend(t)
            return c


# ---------- 7 високорівневих процедур ----------
def GenerateKeyPair(bits=256, e=2 ** 16 + 1):
    while True:
        p = gen_prime(bits)
        q = gen_prime(bits)
        if p == q:
            continue
        phi = (p - 1) * (q - 1)
        if gcd(e, phi) == 1:
            break
    n = p * q
    d = mod_inv(e, phi)
    return (n, e), (d, p, q)


def Encrypt(M, pub):
    n, e = pub
    if not 0 <= M < n:
        raise ValueError("повідомлення має бути в межах 0 <= M < n")
    return mod_pow(M, e, n)


def Decrypt(C, priv_d, n):
    return mod_pow(C, priv_d, n)


def Sign(M, d, n):
    return mod_pow(M, d, n)


def Verify(M, S, pub):
    n, e = pub
    return M == mod_pow(S, e, n)


def SendKey(k, sender_d, sender_n, receiver_pub):
    n1, e1 = receiver_pub
    if sender_n > n1:
        raise ValueError("протокол потребує n1 >= n: згенеруйте іншу пару ключів відправника")
    if not 0 < k < sender_n:
        raise ValueError("ключ має бути в межах 0 < k < n")
    S = Sign(k, sender_d, sender_n)
    k1 = Encrypt(k, receiver_pub)
    S1 = Encrypt(S, receiver_pub)
    return k1, S1


def ReceiveKey(k1, S1, receiver_d1, receiver_n1, sender_pub):
    """Повертає (k, S, ok). ok = True лише якщо всі перевірки пройдено:
    n1 >= n, 0 <= k1, S1 < n1, 0 < k < n, k == S^e mod n."""
    n, e = sender_pub
    if receiver_n1 < n:
        return None, None, False
    if not (0 <= k1 < receiver_n1 and 0 <= S1 < receiver_n1):
        return None, None, False
    k = Decrypt(k1, receiver_d1, receiver_n1)
    S = Decrypt(S1, receiver_d1, receiver_n1)
    if not (0 < k < n):
        return k, S, False
    return k, S, Verify(k, S, sender_pub)


# ---------- Збереження / завантаження ключів ----------
KEYS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "keys.json")


def load_keys(path=KEYS_FILE):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    res = {}
    for name in ("A", "B"):
        k = data[name]
        res[name] = ((int(k["n"], 16), int(k["e"], 16)),
                     (int(k["d"], 16), int(k["p"], 16), int(k["q"], 16)))
    return res


# ---------- Демонстрація ----------
def main():
    """Без аргументів: завантажує keys.json і показує шифрування, підпис, протокол.
    --save: також перезаписує lab_output.txt.
    --new: генерує нові ключі й перезаписує keys.json, lab_output.txt, rejected_candidates.txt."""
    new = "--new" in sys.argv or not os.path.exists(KEYS_FILE)
    base = os.path.dirname(KEYS_FILE)
    out = []
    P = out.append

    if new:
        REJECTED.clear()
        pubA, privA = GenerateKeyPair(256)
        pubB, privB = GenerateKeyPair(256)
        if pubA[0] > pubB[0]:  # потрібно pq <= p1q1
            pubA, privA, pubB, privB = pubB, privB, pubA, privA
        with open(os.path.join(base, "rejected_candidates.txt"), "w", encoding="utf-8") as f:
            for c, r in REJECTED:
                f.write(f"{c}  # {r}\n")
        with open(KEYS_FILE, "w", encoding="utf-8") as f:
            json.dump({
                "A": {"n": hex(pubA[0]), "e": hex(pubA[1]), "d": hex(privA[0]), "p": hex(privA[1]), "q": hex(privA[2])},
                "B": {"n": hex(pubB[0]), "e": hex(pubB[1]), "d": hex(privB[0]), "p": hex(privB[1]), "q": hex(privB[2])},
            }, f, indent=1)
        rej_info = (f"Відкинуто кандидатів: {len(REJECTED)} "
                    f"(пробні ділення: {sum('пробні' in r for _, r in REJECTED)}, "
                    f"Міллер-Рабін: {sum('Міллер' in r for _, r in REJECTED)})")
    else:
        keys = load_keys()
        pubA, privA = keys["A"]
        pubB, privB = keys["B"]
        rpath = os.path.join(base, "rejected_candidates.txt")
        rej_info = None
        if os.path.exists(rpath):
            with open(rpath, encoding="utf-8") as f:
                lines = f.read().splitlines()
            rej_info = (f"Відкинуто кандидатів: {len(lines)} (пробні ділення: "
                        f"{sum('пробні' in l for l in lines)}, Міллер-Рабін: "
                        f"{sum('Міллер' in l for l in lines)}); повний список у rejected_candidates.txt")

    # Проміжні результати Міллера-Рабіна для одного з простих чисел ключів (беремо число з найбільшим s)
    primes = {"p_A": privA[1], "q_A": privA[2], "p_B": privB[1], "q_B": privB[2]}
    def s_of(x):
        t, c = x - 1, 0
        while t % 2 == 0:
            t //= 2
            c += 1
        return c
    pname = max(primes, key=lambda k_: s_of(primes[k_]))
    pr = primes[pname]
    tr = []
    base_x = random.randrange(2, pr - 1)
    res = miller_rabin_base(pr, base_x, tr)
    P(f"=== 1. Міллер-Рабін для простого числа {pname} (одна з основ) ===")
    P(f"{pname} = {pr}")
    P("\n".join(tr))
    P(f"Результат: {'p сильно псевдопросте за цією основою' if res else 'складене'}")

    for name, pub, priv in (("A", pubA, privA), ("B", pubB, privB)):
        n, e = pub
        d, p, q = priv
        phi = (p - 1) * (q - 1)
        P(f"\n=== 3. Ключі абонента {name} ===")
        P(f"p  = {p}\nq  = {q}\nn  = {n}\nphi(n) = (p-1)(q-1) = {phi}\ne  = {e}\nd  = {d}")
        P(f"n = p*q: {n == p * q}; gcd(e, phi) = {gcd(e, phi)}; e*d mod phi = {(e * d) % phi}")
        P(f"розрядність n: {n.bit_length()} біт; p: {p.bit_length()} біт; q: {q.bit_length()} біт")
        M0 = random.randrange(2, n)
        P(f"перевірка (M^e)^d == M: {Decrypt(Encrypt(M0, pub), d, n) == M0}")
    P(f"\nn_A <= n_B: {pubA[0] <= pubB[0]}")
    if rej_info:
        P(rej_info)

    P("\n=== 4. Шифрування, розшифрування, підпис ===")
    for name, pub, priv in (("A", pubA, privA), ("B", pubB, privB)):
        n, _ = pub
        M = random.randrange(1, n)
        C = Encrypt(M, pub)
        Md = Decrypt(C, priv[0], n)
        S = Sign(M, priv[0], n)
        P(f"[{name}] M = {M}\n[{name}] C = {C}\n[{name}] розшифровано збігається: {Md == M}")
        P(f"[{name}] S = {S}\n[{name}] підпис вірний: {Verify(M, S, pub)}; "
          f"підпис підробленого M+1: {Verify(M + 1, S, pub)}")

    P("\n=== 5. Протокол розсилання ключа A -> B ===")
    k = random.randrange(1, pubA[0])
    S = Sign(k, privA[0], pubA[0])
    k1, S1 = SendKey(k, privA[0], pubA[0], pubB)
    k_rec, S_rec, ok = ReceiveKey(k1, S1, privB[0], pubB[0], pubA)
    P("Сторона A:")
    P(f"k  = {k}\nS  = k^d mod n = {S}\nk1 = k^e1 mod n1 = {k1}\nS1 = S^e1 mod n1 = {S1}")
    P("Сторона B:")
    P(f"k  = k1^d1 mod n1 = {k_rec}\nS  = S1^d1 mod n1 = {S_rec}")
    P(f"S збігається з відправленим: {S_rec == S}; k збігається: {k_rec == k}")
    P(f"перевірка k == S^e mod n (підпис A): {ok}")
    P("Негативні перевірки ReceiveKey:")
    bad_k1 = Encrypt(0, pubB)
    bad_S1 = Encrypt(0, pubB)
    P(f"  k = 0 (S = 0): {ReceiveKey(bad_k1, bad_S1, privB[0], pubB[0], pubA)[2]}")
    P(f"  спотворений S1: {ReceiveKey(k1, (S1 + 1) % pubB[0], privB[0], pubB[0], pubA)[2]}")
    P(f"  n1 < n (поміняні місцями ключі): {ReceiveKey(k1, S1, privA[0], pubA[0], pubB)[2]}")

    P("\n=== Hex для asymcryptwebservice ===")
    P(f"A.n = {hex(pubA[0])[2:]}\nA.e = {hex(pubA[1])[2:]}")
    P(f"B.n = {hex(pubB[0])[2:]}\nB.e = {hex(pubB[1])[2:]}")

    text = "\n".join(out)
    if new or "--save" in sys.argv:
        with open(os.path.join(base, "lab_output.txt"), "w", encoding="utf-8") as f:
            f.write(text)
    print(text)


if __name__ == "__main__":
    main()
