from common import extended_gcd, mod_inverse, solve_linear_congruence
from lab1_common import load_and_clean, top_non_overlapping_bigrams

def test_math() -> None:
    print("=== 1. Перевірка математичних функцій ===")
    for x, y in [(240, 46), (200, 961), (31, 961)]:
        d, u, v = extended_gcd(x, y)
        print(f"egcd({x}, {y}) = ({d}, {u}, {v}); перевірка: {x}*({u}) + {y}*({v}) = {x * u + y * v}")

    print("\nОбернені елементи за модулем 961:")
    for val in [200, 441, 711, 31, 62]:
        print(f"  {val}^(-1) mod 961 = {mod_inverse(val, 961)}")

    print("\nЛінійні порівняння:")
    for a, b, n in [(6, 12, 18), (2, 3, 4), (200, 1, 961), (31, 62, 961)]:
        sols = solve_linear_congruence(a, b, n)
        print(f"  {a}x = {b} (mod {n}) -> {len(sols)} розв'язків: {sols[:8]}")
    print()

def analyze_bigrams(filename: str) -> None:
    text = load_and_clean(filename)
    top5 = top_non_overlapping_bigrams(text, 5)
    print(f"=== Топ-5 біграм для {filename} ({len(text)} літер, {len(text) // 2} біграм) ===")
    for bg, cnt, freq in top5:
        print(f"  '{bg}': {cnt} ({freq:.4f})")
    print()

if __name__ == "__main__":
    test_math()
    analyze_bigrams("08.txt")
    analyze_bigrams("V8.txt")