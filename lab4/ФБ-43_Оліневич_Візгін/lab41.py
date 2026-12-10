import random


def gcd(a: int, b: int) -> int:
    """Алгоритм Евкліда для знаходження найбільшого спільного дільника."""
    while b != 0:
        a, b = b, a % b
    return abs(a)


def mod_pow(x: int, alpha: int, m: int) -> int:
    """
    Швидке піднесення до степеня за модулем за схемою Горнера:
    обчислює x^alpha (mod m).
    """
    if m == 1:
        return 0
    x %= m
    y = 1
    # Перебираємо біти показника alpha від старшого (k-1) до молодшого (0)
    for bit in bin(alpha)[2:]:
        y = (y * y) % m
        if bit == "1":
            y = (y * x) % m
    return y


def _generate_small_primes(limit: int = 1000) -> list[int]:
    """Допоміжна функція: решето Ератосфена для списку малих простих чисел."""
    is_prime = [True] * (limit + 1)
    is_prime[0] = is_prime[1] = False
    for i in range(2, int(limit**0.5) + 1):
        if is_prime[i]:
            for j in range(i * i, limit + 1, i):
                is_prime[j] = False
    return [i for i, flag in enumerate(is_prime) if flag]


SMALL_PRIMES = _generate_small_primes(1000)


def trial_division(p: int) -> tuple[bool, int | None]:
    """
    Тест пробних ділень на малі прості дільники.
    Повертає (True, None), якщо кандидат пройшов тест,
    або (False, d), якщо знайдено малий дільник d.
    """
    if p < 2:
        return False, None
    for q in SMALL_PRIMES:
        if p == q:
            return True, None
        if p % q == 0:
            return False, q
    return True, None


def miller_rabin_test(
    p: int, k: int = 40, trace_first_base: bool = False
) -> tuple[bool, dict | None]:
    """
    Імовірнісний тест Міллера-Рабіна.
    Повертає (is_probably_prime, trace_info).
    """
    if p < 2:
        return False, None
    if p in (2, 3):
        return True, None
    if p % 2 == 0:
        return False, None

    # Крок 0. Знаходимо розклад p - 1 = d * 2^s, де d - непарне
    d = p - 1
    s = 0
    while d % 2 == 0:
        d //= 2
        s += 1

    used_bases = set()
    max_possible_bases = p - 3  # інтервал (1, p) містить числа від 2 до p - 2
    rounds = min(k, max_possible_bases)
    trace = None

    for round_idx in range(rounds):
        # Крок 1. Вибираємо випадкове x з інтервалу 1 < x < p, відмінне від попередніх
        while True:
            x = random.randint(2, p - 2)
            if x not in used_bases:
                used_bases.add(x)
                break

        g = gcd(x, p)
        if g > 1:
            return False, None

        # Крок 2. Перевіряємо, чи є p сильно псевдопростим за основою x
        x0 = mod_pow(x, d, p)
        current_trace = {
            "p": p,
            "d": d,
            "s": s,
            "base_x": x,
            "x^d mod p": x0,
            "x_r_steps": [],
            "passed": False,
        }

        is_strong_pseudoprime = False

        # 2.1
        if x0 == 1 or x0 == p - 1:
            is_strong_pseudoprime = True
        else:
            # 2.2 Для r від 1 до s - 1
            xr = x0
            for r in range(1, s):
                xr = (xr * xr) % p
                current_trace["x_r_steps"].append((r, xr))
                if xr == p - 1:
                    is_strong_pseudoprime = True
                    break
                if xr == 1:
                    is_strong_pseudoprime = False
                    break

        current_trace["passed"] = is_strong_pseudoprime

        if trace_first_base and round_idx == 0:
            trace = current_trace

        # 2.3 Якщо не встановлено, що p сильно псевдопросте за основою x -> складене
        if not is_strong_pseudoprime:
            return False, trace

    return True, trace


def find_prime_in_range(
    n0: int, n1: int, k: int = 40, collect_trace: bool = True
) -> tuple[int, dict]:
    """
    Пошук випадкового простого числа з інтервалу [n0, n1].
    Повертає (знайдене_просте_число, статистика_пошуку).
    """
    if n0 > n1 or n1 < 2:
        raise ValueError("Некоректний інтервал [n0, n1].")

    rejected_trial = []        # (кандидат, знайдений малий дільник)
    rejected_miller_rabin = [] # кандидати, що пройшли пробні ділення, але відсіяні Міллером-Рабіним

    while True:
        # Вибираємо випадкове x з інтервалу [n0, n1]
        x = random.randint(n0, n1)
        # m0 - найменше непарне число >= x
        m0 = x if x % 2 == 1 else x + 1
        if m0 > n1:
            continue

        max_i = (n1 - m0) // 2
        for i in range(max_i + 1):
            candidate = m0 + 2 * i

            # 1) Попередній тест пробних ділень
            ok_trial, divisor = trial_division(candidate)
            if not ok_trial:
                rejected_trial.append((candidate, divisor))
                continue

            # 2) Тест Міллера-Рабіна
            ok_mr, trace = miller_rabin_test(
                candidate, k=k, trace_first_base=collect_trace
            )
            if ok_mr:
                info = {
                    "initial_x": x,
                    "m0": m0,
                    "rejected_trial": rejected_trial,
                    "rejected_miller_rabin": rejected_miller_rabin,
                    "miller_rabin_trace": trace,
                }
                return candidate, info
            else:
                rejected_miller_rabin.append(candidate)


def find_prime_bits(bits: int = 256, k: int = 40, collect_trace: bool = True) -> tuple[int, dict]:
    """Пошук випадкового простого числа заданої бітової довжини bits."""
    if bits < 2:
        raise ValueError("Довжина повинна бути щонайменше 2 біти.")
    n0 = 1 << (bits - 1)       # 2^(bits - 1)
    n1 = (1 << bits) - 1       # 2^bits - 1
    return find_prime_in_range(n0, n1, k=k, collect_trace=collect_trace)


if __name__ == "__main__":
    # Демонстрація роботи: пошук 256-бітного простого числа
    prime, details = find_prime_bits(bits=256, k=40, collect_trace=True)

    print(f"Знайдене 256-бітне просте число (hex): {hex(prime)}")
    print(f"Довжина у бітах: {prime.bit_length()}")
    print(f"Кандидатів відсіяно пробними діленнями: {len(details['rejected_trial'])}")
    print(f"Кандидатів відсіяно тестом Міллера-Рабіна: {len(details['rejected_miller_rabin'])}")

    if details["rejected_trial"]:
        cand, div = details["rejected_trial"][0]
        print(f"Приклад відсіяного пробним діленням: {hex(cand)} (ділиться на {div})")
    if details["rejected_miller_rabin"]:
        print(f"Приклад відсіяного Міллером-Рабіним: {hex(details['rejected_miller_rabin'][0])}")

    trace = details["miller_rabin_trace"]
    if trace:
        print("\n--- Проміжні результати тесту Міллера-Рабіна (1-ша основа) ---")
        print(f"s = {trace['s']}")
        print(f"d (hex) = {hex(trace['d'])}")
        print(f"Основа x (hex) = {hex(trace['base_x'])}")
        print(f"x^d mod p (hex) = {hex(trace['x^d mod p'])}")
        for r, xr in trace["x_r_steps"]:
            print(f"  r = {r}: x_r (hex) = {hex(xr)}")
        print(f"Результат для цієї основи: {'пройшов' if trace['passed'] else 'не пройшов'}")