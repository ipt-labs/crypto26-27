import contextlib
import sys
from math import gcd
from random import getrandbits, randrange

sys.stdout.reconfigure(encoding="utf-8")

MR_ROUNDS = 5
PRIME_BITS = 256
TRIAL_LIMIT = 2000


class Tee:
    def __init__(self, *streams):
        self.streams = streams

    def write(self, s):
        for stream in self.streams:
            stream.write(s)

    def flush(self):
        for stream in self.streams:
            stream.flush()


def hx(value):
    return format(value, "X")


def small_primes(limit):
    sieve = bytearray([1]) * (limit + 1)
    sieve[0:2] = b"\x00\x00"
    for i in range(2, int(limit ** 0.5) + 1):
        if sieve[i]:
            sieve[i * i::i] = bytearray(len(range(i * i, limit + 1, i)))
    return [i for i in range(limit + 1) if sieve[i]]


TRIAL_DIVISORS = small_primes(TRIAL_LIMIT)


def trial_division(candidate):
    for prime in TRIAL_DIVISORS:
        if candidate % prime == 0:
            return prime
    return None


def decompose(candidate):
    d, s = candidate - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    return d, s


def strong_pseudoprime(candidate, base, trace=None):
    d, s = decompose(candidate)
    x = pow(base, d, candidate)
    if trace is not None:
        trace.append((0, x))
    if x in (1, candidate - 1):
        return True
    for r in range(1, s):
        x = x * x % candidate
        if trace is not None:
            trace.append((r, x))
        if x == candidate - 1:
            return True
    return False


def is_prime(candidate, rounds=MR_ROUNDS):
    divisor = trial_division(candidate)
    if divisor is not None:
        return False, f"пробні ділення: дільник {divisor}", None
    first_base = None
    for _ in range(rounds):
        base = randrange(2, candidate - 2)
        if first_base is None:
            first_base = base
        if not strong_pseudoprime(candidate, base):
            return False, f"Міллер-Рабін: свідок {hx(base)}", first_base
    return True, None, first_base


def generate_prime(bits=PRIME_BITS, rounds=MR_ROUNDS):
    log = []
    candidate = getrandbits(bits) | (1 << (bits - 1)) | 1
    while True:
        ok, reason, first_base = is_prime(candidate, rounds)
        if ok:
            return candidate, log, first_base
        log.append((candidate, reason))
        candidate += 2


def mod_inverse(value, modulus):
    previous_r, r = modulus, value % modulus
    previous_t, t = 0, 1
    while r:
        quotient, remainder = divmod(previous_r, r)
        previous_r, r = r, remainder
        previous_t, t = t, previous_t - quotient * t
    if previous_r != 1:
        return None
    return previous_t % modulus


def generate_key_pair(bits=PRIME_BITS, rounds=MR_ROUNDS):
    p, p_log, p_base = generate_prime(bits, rounds)
    q, q_log, _ = generate_prime(bits, rounds)
    while q == p:
        q, q_log, _ = generate_prime(bits, rounds)
    phi = (p - 1) * (q - 1)
    e = 65537
    while gcd(e, phi) != 1:
        e += 2
    d = mod_inverse(e, phi)
    return (p * q, e), (d, p, q), (p_log, q_log), p_base


def encrypt(message, addressee_public_key):
    n, e = addressee_public_key
    return pow(message, e, n)


def decrypt(ciphertext, own_private_key):
    d, p, q = own_private_key
    return pow(ciphertext, d, p * q)


def sign(message, own_private_key):
    d, p, q = own_private_key
    return pow(message, d, p * q)


def verify(message, signature, signer_public_key):
    n, e = signer_public_key
    return pow(signature, e, n) == message


def send_key(key, sender_private_key, recipient_public_key):
    signature = sign(key, sender_private_key)
    return (encrypt(key, recipient_public_key),
            encrypt(signature, recipient_public_key))


def receive_key(transmission, recipient_private_key, sender_public_key):
    k1, s1 = transmission
    key = decrypt(k1, recipient_private_key)
    signature = decrypt(s1, recipient_private_key)
    return key, signature, verify(key, signature, sender_public_key)


def print_prime_report(label, prime, log):
    trial = sum(reason.startswith("пробні") for _, reason in log)
    print(f"\n{label} = {hx(prime)} ({prime.bit_length()} біт)")
    print(f"кандидатів: {len(log) + 1}, відкинуто: {len(log)} "
          f"(ділення: {trial}, МР: {len(log) - trial})")
    for candidate, reason in log[:2]:
        print(f"  {hx(candidate)} - {reason}")


def print_mr_trace(prime, base):
    d, s = decompose(prime)
    trace = []
    strong_pseudoprime(prime, base, trace)
    print(f"\nМіллер-Рабін для p = {hx(prime)[:16]}…")
    print(f"a = {hx(base)}")
    print(f"p - 1 = d·2^s: d = {hx(d)}, s = {s}")
    for r, x in trace:
        source = "a^d mod p" if r == 0 else f"x_{r - 1}^2 mod p"
        print(f"  x_{r} = {source} = {hx(x)}")
    label = "1" if trace[-1][1] == 1 else "p - 1"
    print(f"  p сильно псевдопросте: x_{trace[-1][0]} = {label}")


def main():
    print("Лабораторна робота 4. RSA")
    print(f"Прості: {PRIME_BITS} біт, ділення до {TRIAL_LIMIT}, "
          f"Міллер-Рабін: {MR_ROUNDS} раундів (4^-5)")

    print("\n=== 1. Прості числа та ключі ===")
    first = generate_key_pair()
    second = generate_key_pair()
    a_pair, b_pair = sorted((first, second), key=lambda pair: pair[0][0])
    (n, e), (d, p, q), (p_log, q_log), p_base = a_pair
    (n1, e1), (d1, p1, q1), (p1_log, q1_log), _ = b_pair
    a_public, a_private = (n, e), (d, p, q)
    b_public, b_private = (n1, e1), (d1, p1, q1)

    print_prime_report("p", p, p_log)
    print_prime_report("q", q, q_log)
    print_prime_report("p₁", p1, p1_log)
    print_prime_report("q₁", q1, q1_log)
    print_mr_trace(p, p_base)
    print(f"\npq ≤ p₁q₁: {n.bit_length()} ≤ {n1.bit_length()} біт - {n <= n1}")

    print("\n=== 2. Параметри RSA ===")
    phi = (p - 1) * (q - 1)
    print("А: відкритий (n, e), секретний (d, p, q)")
    print(f"n = {hx(n)} ({n.bit_length()} біт)")
    print(f"e = {hx(e)} ({e})")
    print(f"d = {hx(d)}")
    print(f"φ(n) = {hx(phi)}")
    print(f"p·q = n: {p * q == n}")
    print(f"gcd(e, φ(n)) = 1: {gcd(e, phi) == 1}")
    print(f"e·d ≡ 1 (mod φ(n)): {(e * d) % phi == 1}")
    print("B: відкритий (n₁, e₁), секретний (d₁, p₁, q₁)")
    print(f"n₁ = {hx(n1)} ({n1.bit_length()} біт)")
    print(f"e₁ = {hx(e1)} ({e1})")
    print(f"d₁ = {hx(d1)}")

    print("\n=== 3. Шифрування, підпис ===")
    message = randrange(1, n)
    print(f"M = {hx(message)} ({message.bit_length()} біт)")

    c_a = encrypt(message, a_public)
    m_a = decrypt(c_a, a_private)
    print(f"C = M^e mod n = {hx(c_a)}")
    print(f"M = C^d mod n = {hx(m_a)} - {m_a == message}")

    c_b = encrypt(message, b_public)
    m_b = decrypt(c_b, b_private)
    print(f"C₁ = M^e₁ mod n₁ = {hx(c_b)}")
    print(f"M = C₁^d₁ mod n₁ = {hx(m_b)} - {m_b == message}")

    s_a = sign(message, a_private)
    print(f"S = M^d mod n = {hx(s_a)}")
    print(f"S^e mod n == M - {verify(message, s_a, a_public)}")
    s_b = sign(message, b_private)
    print(f"S₁ = M^d₁ mod n₁ = {hx(s_b)}")
    print(f"S₁^e₁ mod n₁ == M - {verify(message, s_b, b_public)}")

    print("\n=== 4. Протокол розсилання ключа ===")
    key = randrange(1, n)
    print(f"k = {hx(key)} ({key.bit_length()} біт), 0 < k < n")
    signature = sign(key, a_private)
    print(f"S = k^d mod n = {hx(signature)}")
    k1, s1 = send_key(key, a_private, b_public)
    print(f"k₁ = k^e₁ mod n₁ = {hx(k1)}")
    print(f"S₁ = S^e₁ mod n₁ = {hx(s1)}")
    print("передано (k₁, S₁)")

    received_key, received_signature, ok = receive_key((k1, s1), b_private, a_public)
    print(f"k = k₁^d₁ mod n₁ = {hx(received_key)} - {received_key == key}")
    print(f"S = S₁^d₁ mod n₁ = {hx(received_signature)}")
    print(f"S^e mod n == k - {ok}")
    print("конфіденційність: (e₁, n₁) B; справжність: d абонента А")

    with open("keys.txt", "w", encoding="utf-8") as file:
        file.write("# Абонент А: відкритий ключ (e, n), секретний (d, p, q)\n")
        file.write(f"a_e = {hx(e)}\na_n = {hx(n)}\na_d = {hx(d)}\n"
                   f"a_p = {hx(p)}\na_q = {hx(q)}\n")
        file.write("\n# Абонент B: відкритий ключ (e1, n1), секретний (d1, p1, q1)\n")
        file.write(f"b_e = {hx(e1)}\nb_n = {hx(n1)}\nb_d = {hx(d1)}\n"
                   f"b_p = {hx(p1)}\nb_q = {hx(q1)}\n")
    print("\nКлючі: keys.txt")


if __name__ == "__main__":
    with open("results.txt", "w", encoding="utf-8") as file, \
            contextlib.redirect_stdout(Tee(sys.__stdout__, file)):
        main()
