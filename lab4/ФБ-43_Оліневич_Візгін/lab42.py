from lab41 import find_prime_bits


def generate_distinct_prime_pair(bits: int = 256, k: int = 40) -> tuple[tuple[int, dict], tuple[int, dict]]:
    """Генерує пару різних простих чисел заданої бітової довжини."""
    p, info_p = find_prime_bits(bits=bits, k=k, collect_trace=True)
    while True:
        q, info_q = find_prime_bits(bits=bits, k=k, collect_trace=True)
        if q != p:
            return (p, info_p), (q, info_q)


def generate_rsa_primes_for_ab(bits: int = 256, k: int = 40) -> dict:
    """
    Генерує дві пари простих чисел (p, q) для абонента A та (p1, q1) для абонента B
    довжиною не менше bits біт із виконанням умови p*q <= p1*q1.
    """
    if bits < 256:
        raise ValueError("Згідно із завданням довжина простих чисел має бути щонайменше 256 біт.")

    pair_a = generate_distinct_prime_pair(bits=bits, k=k)
    pair_b = generate_distinct_prime_pair(bits=bits, k=k)

    (p, info_p), (q, info_q) = pair_a
    (p1, info_p1), (q1, info_q1) = pair_b

    # Гарантуємо виконання умови pq <= p1q1
    if p * q > p1 * q1:
        p, q, p1, q1 = p1, q1, p, q
        info_p, info_q, info_p1, info_q1 = info_p1, info_q1, info_p, info_q

    return {
        "A": {"p": p, "q": q, "info_p": info_p, "info_q": info_q},
        "B": {"p1": p1, "q1": q1, "info_p1": info_p1, "info_q1": info_q1},
    }


def _print_prime_report(name: str, value: int, info: dict) -> None:
    print(f"\n=== Просте число {name} ({value.bit_length()} біт) ===")
    print(f"{name} (hex) = {hex(value)}")
    print(f"{name} (dec) = {value}")
    print(f"Відкинуто пробними діленнями: {len(info['rejected_trial'])}")
    if info["rejected_trial"]:
        examples = ", ".join(f"{hex(c)} (дільник {d})" for c, d in info["rejected_trial"][:3])
        print(f"  Приклади (пробні ділення): {examples}")
    print(f"Відкинуто тестом Міллера-Рабіна: {len(info['rejected_miller_rabin'])}")
    if info["rejected_miller_rabin"]:
        examples = ", ".join(hex(c) for c in info["rejected_miller_rabin"][:3])
        print(f"  Приклади (Міллер-Рабін): {examples}")


if __name__ == "__main__":
    primes_data = generate_rsa_primes_for_ab(bits=256, k=40)

    p = primes_data["A"]["p"]
    q = primes_data["A"]["q"]
    p1 = primes_data["B"]["p1"]
    q1 = primes_data["B"]["q1"]

    _print_prime_report("p", p, primes_data["A"]["info_p"])
    _print_prime_report("q", q, primes_data["A"]["info_q"])
    _print_prime_report("p1", p1, primes_data["B"]["info_p1"])
    _print_prime_report("q1", q1, primes_data["B"]["info_q1"])

    n = p * q
    n1 = p1 * q1
    print("\n=== Перевірка умов етапу 2 ===")
    print(f"p != q: {p != q}")
    print(f"p1 != q1: {p1 != q1}")
    print(f"n  = p * q   (hex, {n.bit_length()} біт): {hex(n)}")
    print(f"n1 = p1 * q1 (hex, {n1.bit_length()} біт): {hex(n1)}")
    print(f"Умова pq <= p1q1 виконується: {n <= n1}")

    # Проміжні результати тесту Міллера-Рабіна для одного зі згенерованих чисел (p)
    trace = primes_data["A"]["info_p"]["miller_rabin_trace"]
    print("\n=== Проміжні результати Міллера-Рабіна для p (1-ша основа) ===")
    print(f"s = {trace['s']}")
    print(f"d (hex) = {hex(trace['d'])}")
    print(f"x (hex) = {hex(trace['base_x'])}")
    print(f"x^d mod p (hex) = {hex(trace['x^d mod p'])}")
    for r, xr in trace["x_r_steps"]:
        print(f"  r = {r}: x_r (hex) = {hex(xr)}")
    print(f"Пройшов перевірку за цією основою: {trace['passed']}")