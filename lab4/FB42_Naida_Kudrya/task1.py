import random

from common import DEFAULT_ROUNDS, generate_prime


def main() -> None:
    random.seed(8)
    p, info = generate_prime(bits=256, rounds=DEFAULT_ROUNDS, keep_example=True)
    stats = info["stats"]
    example = info["example"]

    print("ЗАВДАННЯ 1. ГЕНЕРАЦІЯ ВИПАДКОВОГО ПРОСТОГО ЧИСЛА")
    print()
    print("Згенероване ймовірно просте число:")
    print("p =", p)
    print("Бітова довжина:", p.bit_length())
    print()
    print("Статистика пошуку:")
    print("  перевірено кандидатів:", stats["candidates"])
    print("  відкинуто пробними діленнями:", stats["rejected_trial"])
    print("  відкинуто тестом Міллера—Рабіна:", stats["rejected_miller"])
    print()

    print("Приклади кандидатів, що не пройшли перевірку:")
    for candidate, divisor in stats["trial_examples"]:
        print(f"  пробне ділення (дільник {divisor}): {candidate}")
    for candidate in stats["miller_examples"]:
        print(f"  тест Міллера—Рабіна: {candidate}")
    print()

    if example is None:
        print("Проміжні результати Міллера—Рабіна недоступні.")
        return

    s = example["s"]
    d = example["d"]
    base = example["a"]
    values = example["values"]

    print("Проміжні результати тесту Міллера—Рабіна для p:")
    print(f"p - 1 = 2^{s} * {d}")
    print("s =", s)
    print("d =", d)
    print("Використана основа a =", base)
    print("x0 = a^d mod p =", values[0])

    for r, value in enumerate(values[1:], start=1):
        print(f"x{r} = x{r - 1}^2 mod p = {value}")

    if values[0] == 1:
        print("Раунд пройдено: x0 = 1")
    elif values[0] == p - 1:
        print("Раунд пройдено: x0 = p - 1")
    else:
        print("Раунд пройдено: один із наступних квадратів дорівнює p - 1")
    print()
    print("Для решти", DEFAULT_ROUNDS - 1, "основ тест також пройдено.")


if __name__ == "__main__":
    main()
