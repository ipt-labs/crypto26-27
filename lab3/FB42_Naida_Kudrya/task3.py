from collections import Counter
from common import MOD, decrypt_bigram_nums, encrypt_bigram_nums, mod_inverse
from lab1_common import (
    ALPHABETS,
    bigram_nums_to_text,
    load_and_clean,
    text_to_bigram_nums,
    top_non_overlapping_bigrams,
)
from task2 import generate_candidates_with_stats

def evaluate_text(text: str) -> tuple[bool, float, float, int]:
    n = len(text)
    counts = Counter(text)
    f_common = (counts["о"] + counts["а"] + counts["е"]) / n
    r_rare = (counts["ф"] + counts["щ"] + counts["ь"]) / n

    forbidden = ("шы", "щы", "жы", "чы", "ьы", "ыь", "ьь", "ыы", "уь", "аь", "оь", "еь", "иь", "йь")
    bad_count = sum(text.count(bg) for bg in forbidden)

    passed = (f_common > 0.20) and (r_rare < 0.05)
    return passed, f_common, r_rare, bad_count

def solve_file(input_file: str, output_file: str) -> None:
    cipher_text = load_and_clean(input_file)
    c_top5 = [bg for bg, _, _ in top_non_overlapping_bigrams(cipher_text, 5)]
    print(f"==========================================")
    print(f"Файл: {input_file} | Літер: {len(cipher_text)} | Топ-5: {c_top5}")

    best_candidate = None

    for alpha_name, alpha_str in ALPHABETS.items():
        cipher_nums = text_to_bigram_nums(cipher_text, alpha_str)
        candidates, stats = generate_candidates_with_stats(c_top5, alpha_str)
        passed_list = []

        for a, b, pair1, pair2 in candidates:
            plain_nums = decrypt_bigram_nums(cipher_nums, a, b)
            if plain_nums is None:
                continue
            plain_text = bigram_nums_to_text(plain_nums, alpha_str)
            passed, f_val, r_val, bad_val = evaluate_text(plain_text)
            if passed:
                passed_list.append((bad_val, -f_val, r_val, a, b, pair1, pair2, plain_text))

        print(f"\n[Алфавіт {alpha_name}: {alpha_str}]")
        print(f"  Статистика: зіставлень={stats['pairs_total']}, без розв'язків={stats['no_solution']}, "
              f"кілька коренів={stats['multi_roots']}, коренів a={stats['total_roots']}, "
              f"відкинуто={stats['rejected_gcd']}, різних ключів={stats['unique_keys']}")
        print(f"  Пройшли частотний фільтр: {len(passed_list)}")

        for bad_val, neg_f, r_val, a, b, pair1, pair2, plain_text in passed_list:
            inv_a = mod_inverse(a, MOD)
            print(f"  -> Кандидат: a={a}, b={b}, a^(-1)={inv_a} | f={-neg_f:.4f}, r={r_val:.4f}, bad={bad_val}")
            print(f"     Зіставлення: {pair1}, {pair2}")
            print(f"     Початок: {plain_text[:110]}")

            score = (bad_val, neg_f, r_val)
            if best_candidate is None or score < best_candidate[0]:
                best_candidate = (score, alpha_name, alpha_str, a, b, plain_text, cipher_nums)

    if best_candidate is not None:
        _, alpha_name, alpha_str, a, b, plain_text, cipher_nums = best_candidate
        # Контрольна перевірка зворотним шифруванням
        re_encrypted = encrypt_bigram_nums(text_to_bigram_nums(plain_text, alpha_str), a, b)
        assert re_encrypted == cipher_nums, "Помилка контрольного шифрування!"

        with open(output_file, "w", encoding="utf-8") as f:
            f.write(plain_text)
        print(f"\n[+] ОБРАНО НАЙКРАЩИЙ ВАРІАНТ: Алфавіт {alpha_name}, ключ (a={a}, b={b})")
        print(f"[+] Зворотне шифрування збіглося на 100%. Збережено у {output_file}\n")

if __name__ == "__main__":
    solve_file("08.txt", "decrypted_08.txt")
    solve_file("V8.txt", "decrypted_V8.txt")