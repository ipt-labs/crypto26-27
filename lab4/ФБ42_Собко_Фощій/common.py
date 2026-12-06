import random
import json
from pathlib import Path
from math import gcd

BITS = 256
ROUNDS = 40
RESULTS = Path(__file__).resolve().parent / "results"

SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31,
                37, 41, 43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)
def egcd(a, b):
    if b == 0:
        return a, 1, 0
    g, x, y = egcd(b, a % b)
    return g, y, x - (a // b) * y
def inverse(a, m):
    g, x, _ = egcd(a, m)
    if g != 1:
        raise ValueError("Обернений елемент не існує")
    return x % m
def mod_pow(x, e, n):
    y = 1 % n
    for bit in bin(e)[2:]:
        y = y * y % n
        if bit == "1":
            y = y * x % n
    return y
def miller_rabin(n, rounds=ROUNDS):
    if n < 2:
        return False, "n < 2", None
    for p in SMALL_PRIMES:
        if n % p == 0:
            return n == p, f"Пробне ділення на {p}", None
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    used = set()
    trace = None
    while len(used) < min(rounds, n - 3):
        a = random.randrange(2, n - 1)
        if a in used:
            continue
        used.add(a)
        if gcd(a, n) != 1:
            return False, f"НСД для основи {a} не дорівнює 1", None
        x = mod_pow(a, d, n)
        values = [x]
        passed = x in (1, n - 1)
        if not passed:
            for _ in range(s - 1):
                x = x * x % n
                values.append(x)
                if x == n - 1:
                    passed = True
                    break
                if x == 1:
                    break
        if not passed:
            return False, f"Міллер-Рабін: основа {a}", None
        if trace is None:
            trace = {"n": n, "a": a, "d": d, "s": s, "values": values}
    return True, "Міллер-Рабін пройдено", trace
def generate_prime(bits=BITS, interval=None):
    low, high = interval if interval is not None else (
        2**(bits - 1), 2**bits - 1
    )
    if low < 2 or low > high:
        raise ValueError("Некоректний інтервал")
    start = random.randint(low, high)
    log = []
    for left, right in ((start, high), (low, start - 1)):
        candidates = range(left | 1, right + 1, 2)
        if left == 2 and right >= 2:
            return 2, [(2, True, "Мале просте число")], None
        for n in candidates:
            ok, reason, trace = miller_rabin(n)
            log.append((n, ok, reason))
            if ok:
                return n, log, trace
    raise ValueError("Простих чисел не знайдено")
def print_trace(trace):
    if trace is None:
        return
    print("n =", trace["n"])
    print("a =", trace["a"])
    print("gcd(a, n) =", gcd(trace["a"], trace["n"]))
    print("d =", trace["d"])
    print("s =", trace["s"])
    for r, x in enumerate(trace["values"]):
        print(f"x_{r} = {x}")
def print_candidates(log):
    for n, ok, reason in log:
        print(n, "Прийнято" if ok else "Відхилено", reason)
def save(name, data):
    RESULTS.mkdir(exist_ok=True)
    (RESULTS / name).write_text(json.dumps(data, indent=2),
                                encoding="utf-8")
def load(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))
def GenerateKeyPair(p, q):
    if p == q or min(p, q) < 3:
        raise ValueError("Некоректні p та q")
    if not all(miller_rabin(x)[0] for x in (p, q)):
        raise ValueError("p та q повинні бути простими")
    n = p * q
    phi = (p - 1) * (q - 1)
    e = 65537
    while not 2 <= e < phi or gcd(e, phi) != 1:
        e = random.randrange(2, phi)
    d = inverse(e, phi)
    return (n, e), (d, p, q)
def Encrypt(M, key):
    n, e = key
    if not 0 <= M < n:
        raise ValueError("Некоректне повідомлення")
    return mod_pow(M, e, n)
def Decrypt(C, key):
    n, d = key
    if not 0 <= C < n:
        raise ValueError("Некоректна криптограма")
    return mod_pow(C, d, n)
def Sign(M, key):
    n, d = key
    if not 0 <= M < n:
        raise ValueError("Некоректне повідомлення")
    return mod_pow(M, d, n)
def Verify(M, S, key):
    n, e = key
    return 0 <= M < n and 0 <= S < n and mod_pow(S, e, n) == M
def SendKey(k, private_a, public_b):
    n, _ = private_a
    n1, _ = public_b
    if not 0 < k < n <= n1:
        raise ValueError("Некоректні параметри протоколу")
    S = Sign(k, private_a)
    return Encrypt(k, public_b), Encrypt(S, public_b)
def ReceiveKey(packet, private_b, public_a):
    if private_b[0] < public_a[0]:
        raise ValueError("Некоректні модулі")
    k = Decrypt(packet[0], private_b)
    S = Decrypt(packet[1], private_b)
    if not 0 < k < public_a[0] or not Verify(k, S, public_a):
        raise ValueError("Ключ або підпис некоректний")
    return k
def public(key):
    return key["n"], key["e"]
def private(key):
    return key["n"], key["d"]