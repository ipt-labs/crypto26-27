from itertools import permutations
from common import MOD, extended_gcd, solve_linear_congruence
from lab1_common import ALPHABETS, bigram_to_num, load_and_clean, top_non_overlapping_bigrams

RUSSIAN_TOP5 = ["ст", "но", "то", "на", "ен"]

def generate_candidates_with_stats(cipher_top5: list[str], alphabet: str) -> tuple[list[tuple[int, int, str, str]], dict]:
    plain_nums = [(bg, bigram_to_num(bg, alphabet)) for bg in RUSSIAN_TOP5]
    cipher_nums = [(bg, bigram_to_num(bg, alphabet)) for bg in cipher_top5]

    stats = {
        "pairs_total": 0,
        "no_solution": 0,
        "multi_roots": 0,
        "total_roots": 0,
        "rejected_gcd": 0,
        "unique_keys": 0,
    }
    seen_keys = {}

    for (p1, x1), (p2, x2) in permutations(plain_nums, 2):
        dx = (x1 - x2) % MOD
        for (c1, y1), (c2, y2) in permutations(cipher_nums, 2):
            stats["pairs_total"] += 1
            dy = (y1 - y2) % MOD
            roots = solve_linear_congruence(dx, dy, MOD)
            if not roots:
                stats["no_solution"] += 1
                continue
            if len(roots) > 1:
                stats["multi_roots"] += 1
            stats["total_roots"] += len(roots)

            for a in roots:
                if a == 0 or extended_gcd(a, MOD)[0] != 1:
                    stats["rejected_gcd"] += 1
                    continue
                b = (y1 - a * x1) % MOD
                if (a, b) not in seen_keys:
                    seen_keys[(a, b)] = (f"{p1}->{c1}", f"{p2}->{c2}")

    stats["unique_keys"] = len(seen_keys)
    result = [(a, b, pair1, pair2) for (a, b), (pair1, pair2) in sorted(seen_keys.items())]
    return result, stats

if __name__ == "__main__":
    for fname in ("08.txt", "V8.txt"):
        txt = load_and_clean(fname)
        c_top5 = [bg for bg, _, _ in top_non_overlapping_bigrams(txt, 5)]
        for alpha_name, alpha_str in ALPHABETS.items():
            _, st = generate_candidates_with_stats(c_top5, alpha_str)
            print(f"{fname} [Алфавіт {alpha_name}]: {st}")