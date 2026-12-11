"""Арифметика та ймовірнісний тест простоти для практикуму."""

from random import SystemRandom


RNG = SystemRandom()
ROUNDS = 32
SMALL_PRIMES = (
    2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41,
    43, 47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97,
)


def mod_power(base, exponent, modulus):
    """Обчислює степінь за двійковою схемою Горнера."""
    if exponent < 0 or modulus < 1:
        raise ValueError("Очікується невід’ємний показник і додатний модуль.")
    result = 1 % modulus
    base %= modulus
    for bit in bin(exponent)[2:]:
        result = result * result % modulus
        if bit == "1":
            result = result * base % modulus
    return result


def gcd(a, b):
    a, b = abs(a), abs(b)
    while b:
        a, b = b, a % b
    return a


def inverse(a, modulus):
    if modulus < 2:
        raise ValueError("Модуль має бути більшим за одиницю.")
    old_r, r = modulus, a % modulus
    old_t, t = 0, 1
    while r:
        quotient = old_r // r
        old_r, r = r, old_r - quotient * r
        old_t, t = t, old_t - quotient * t
    if old_r != 1:
        raise ValueError("Оберненого елемента немає.")
    return old_t % modulus


def check_prime(n, rounds=ROUNDS):
    """Повертає (результат, причина відмови, журнал проведених раундів)."""
    if rounds < 1:
        raise ValueError("Кількість раундів має бути додатною.")
    if n < 2:
        return False, {"reason": "below_two"}, []
    for divisor in SMALL_PRIMES:
        if n == divisor:
            return True, None, []
        if n % divisor == 0:
            return False, {"reason": "trial_division", "divisor": divisor}, []

    t, s = n - 1, 0
    while t % 2 == 0:
        t //= 2
        s += 1

    records = []
    for index in range(1, rounds + 1):
        a = RNG.randrange(2, n - 1)
        common = gcd(a, n)
        residues = []
        if common == 1:
            y = mod_power(a, t, n)
            residues.append(y)
            if y not in (1, n - 1):
                for _ in range(s - 1):
                    y = y * y % n
                    residues.append(y)
                    if y in (1, n - 1):
                        break
        record = {
            "round": index, "a": a, "gcd": common, "s": s, "t": t,
            "residues": residues,
        }
        records.append(record)
        passed = common == 1 and (residues[0] == 1 or residues[-1] == n - 1)
        if not passed:
            return False, {"reason": "miller_rabin", "witness": a}, records
    return True, None, records


def generate_prime(bits=256, rounds=ROUNDS):
    """Генерує число заданої довжини та зберігає слід пошуку."""
    if bits < 2:
        raise ValueError("Потрібно щонайменше два біти.")
    rejected = []
    while True:
        candidate = RNG.getrandbits(bits) | (1 << (bits - 1)) | 1
        accepted, reason, records = check_prime(candidate, rounds)
        if accepted:
            return candidate, records, rejected
        rejected.append({"candidate": candidate, **reason})
