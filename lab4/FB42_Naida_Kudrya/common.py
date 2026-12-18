import random

SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47)
DEFAULT_E = 65537
DEFAULT_ROUNDS = 40

def gcd(a: int, b: int) -> int:
    while b:
        a, b = b, a % b
    return a


def extended_gcd(a: int, b: int) -> tuple[int, int, int]:
    old_r, r = a, b
    old_x, x = 1, 0
    old_y, y = 0, 1
    while r:
        q = old_r // r
        old_r, r = r, old_r - q * r
        old_x, x = x, old_x - q * x
        old_y, y = y, old_y - q * y
    return old_r, old_x, old_y


def mod_inverse(a: int, modulus: int) -> int:
    g, x, _ = extended_gcd(a % modulus, modulus)
    if g != 1:
        raise ValueError(f"{a} не має оберненого за модулем {modulus}")
    return x % modulus


def mod_pow(base: int, exponent: int, modulus: int) -> int:
    if modulus <= 0:
        raise ValueError("Модуль має бути додатним")
    if exponent < 0:
        raise ValueError("Показник має бути невід'ємним")

    result = 1
    base %= modulus
    while exponent:
        if exponent & 1:
            result = result * base % modulus
        base = base * base % modulus
        exponent >>= 1
    return result

def trial_division(number: int, primes: tuple[int, ...] = SMALL_PRIMES) -> int | None:
    for prime in primes:
        if number == prime:
            return None
        if number % prime == 0:
            return prime
    return None


def miller_rabin(
    number: int, rounds: int = DEFAULT_ROUNDS, keep_example: bool = False
) -> tuple[bool, dict | None]:

    if rounds < 1:
        raise ValueError("Кількість раундів має бути додатною")
    if number < 2:
        return False, None
    if number in (2, 3):
        return True, None
    if number % 2 == 0:
        return False, None

    d = number - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    example = None
    for round_index in range(rounds):
        base = random.randrange(2, number - 1)
        x = mod_pow(base, d, number)
        values = [x]
        passed = x == 1 or x == number - 1

        if not passed:
            for _ in range(1, s):
                x = x * x % number
                values.append(x)
                if x == number - 1:
                    passed = True
                    break
                if x == 1:
                    break

        if not passed:
            return False, None

        if keep_example and round_index == 0:
            example = {
                "s": s,
                "d": d,
                "a": base,
                "values": values,
                "number": number,
            }

    return True, example


def generate_prime(
    bits: int = 256,
    rounds: int = DEFAULT_ROUNDS,
    keep_example: bool = False,
) -> tuple[int, dict]:

    if bits < 8:
        raise ValueError("Довжина має бути не меншою за 8 біт")

    stats = {
        "candidates": 0,
        "rejected_trial": 0,
        "rejected_miller": 0,
        "trial_examples": [],
        "miller_examples": [],
    }
    example = None

    while True:
        candidate = random.getrandbits(bits)
        candidate |= (1 << (bits - 1)) | 1
        stats["candidates"] += 1

        divisor = trial_division(candidate)
        if divisor is not None:
            stats["rejected_trial"] += 1
            if len(stats["trial_examples"]) < 3:
                stats["trial_examples"].append((candidate, divisor))
            continue

        is_prime, candidate_example = miller_rabin(candidate, rounds, keep_example)
        if is_prime:
            if keep_example:
                example = candidate_example
            return candidate, {"bits": bits, "rounds": rounds, "stats": stats, "example": example}

        stats["rejected_miller"] += 1
        if len(stats["miller_examples"]) < 3:
            stats["miller_examples"].append(candidate)


def generate_pair(bits: int = 256) -> tuple[int, int]:
    p, _ = generate_prime(bits)
    q, _ = generate_prime(bits)
    while q == p:
        q, _ = generate_prime(bits)
    return p, q


def generate_two_pairs(bits: int = 256) -> tuple[int, int, int, int]:
    p, q = generate_pair(bits)
    p1, q1 = generate_pair(bits)

    if p * q > p1 * q1:
        p, q, p1, q1 = p1, q1, p, q

    return p, q, p1, q1

def GenerateKeyPair(
    p: int, q: int, e: int = DEFAULT_E
) -> tuple[tuple[int, int], tuple[int, int, int]]:

    if p == q:
        raise ValueError("p і q повинні бути різними")

    n = p * q
    phi = (p - 1) * (q - 1)

    if not 1 < e < phi:
        raise ValueError("Показник e має задовольняти 1 < e < phi(n)")
    if gcd(e, phi) != 1:
        raise ValueError("gcd(e, phi(n)) повинен дорівнювати 1")

    d = mod_inverse(e, phi)
    return (n, e), (d, p, q)


def Encrypt(message: int, public_key: tuple[int, int]) -> int:
    n, e = public_key
    if not 0 <= message < n:
        raise ValueError("Повідомлення має задовольняти 0 <= M < n")
    return mod_pow(message, e, n)


def Decrypt(ciphertext: int, private_key: tuple[int, int, int]) -> int:
    d, p, q = private_key
    n = p * q
    if not 0 <= ciphertext < n:
        raise ValueError("Криптограма має задовольняти 0 <= C < n")
    return mod_pow(ciphertext, d, n)


def Sign(message: int, private_key: tuple[int, int, int]) -> int:
    d, p, q = private_key
    n = p * q
    if not 0 <= message < n:
        raise ValueError("Повідомлення має задовольняти 0 <= M < n")
    return mod_pow(message, d, n)


def Verify(
    message: int, signature: int, public_key: tuple[int, int]
) -> bool:
    n, e = public_key
    if not 0 <= message < n or not 0 <= signature < n:
        return False
    return mod_pow(signature, e, n) == message


def SendKey(
    key: int,
    private_key_a: tuple[int, int, int],
    public_key_b: tuple[int, int],
) -> tuple[int, int]:

    d, p, q = private_key_a
    n = p * q
    n1, e1 = public_key_b

    if not 0 < key < n:
        raise ValueError("Ключ має задовольняти 0 < k < n")
    if n > n1:
        raise ValueError("Потрібно n <= n1, інакше підпис не вміститься в модуль B")

    signature = mod_pow(key, d, n)
    return mod_pow(key, e1, n1), mod_pow(signature, e1, n1)


def ReceiveKey(
    encrypted_key: int,
    encrypted_signature: int,
    private_key_b: tuple[int, int, int],
    public_key_a: tuple[int, int],
) -> int | None:
    d1, p1, q1 = private_key_b
    n1 = p1 * q1
    n, e = public_key_a

    if n > n1:
        return None

    key = mod_pow(encrypted_key, d1, n1)
    signature = mod_pow(encrypted_signature, d1, n1)

    if not 0 < key < n:
        return None
    if mod_pow(signature, e, n) != key:
        return None

    return key

def save_keys(
    filename: str,
    public_a: tuple[int, int],
    private_a: tuple[int, int, int],
    public_b: tuple[int, int],
    private_b: tuple[int, int, int],
) -> None:
    n, e = public_a
    d, p, q = private_a
    n1, e1 = public_b
    d1, p1, q1 = private_b

    values = (
        ("p", p),
        ("q", q),
        ("n", n),
        ("phi", (p - 1) * (q - 1)),
        ("e", e),
        ("d", d),
        ("p1", p1),
        ("q1", q1),
        ("n1", n1),
        ("phi1", (p1 - 1) * (q1 - 1)),
        ("e1", e1),
        ("d1", d1),
    )

    with open(filename, "w", encoding="utf-8") as file:
        for name, value in values:
            file.write(f"{name} = {value}\n")


def load_keys(
    filename: str = "keys.txt",
) -> tuple[
    tuple[int, int],
    tuple[int, int, int],
    tuple[int, int],
    tuple[int, int, int],
]:
    values = {}
    with open(filename, "r", encoding="utf-8") as file:
        for line in file:
            if line.strip():
                name, value = line.split("=", 1)
                values[name.strip()] = int(value.strip())

    public_a = (values["n"], values["e"])
    private_a = (values["d"], values["p"], values["q"])
    public_b = (values["n1"], values["e1"])
    private_b = (values["d1"], values["p1"], values["q1"])
    return public_a, private_a, public_b, private_b
