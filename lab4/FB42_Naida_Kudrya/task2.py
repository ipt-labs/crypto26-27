import random

from common import generate_two_pairs


def main() -> None:
    random.seed(8)
    p, q, p1, q1 = generate_two_pairs(bits=256)

    print("ЗАВДАННЯ 2. ДВІ ПАРИ ПРОСТИХ ЧИСЕЛ")
    print()
    print("Абонент A:")
    print("p =", p)
    print("q =", q)
    print()
    print("Абонент B:")
    print("p1 =", p1)
    print("q1 =", q1)
    print()
    print("Бітові довжини:")
    for name, value in (("p", p), ("q", q), ("p1", p1), ("q1", q1)):
        print(f"  {name}: {value.bit_length()} біт")
    print()
    print("Добутки:")
    print("p * q =", p * q)
    print("p1 * q1 =", p1 * q1)
    print()
    print("Перевірка p * q <= p1 * q1:", p * q <= p1 * q1)


if __name__ == "__main__":
    main()
