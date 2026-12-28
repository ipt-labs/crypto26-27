import csv
import math
import random
import re
from collections import Counter

ALPHABET_NO_SPACE = "абвгдежзийклмнопрстуфхцчшщыьэюя"
ALPHABET_WITH_SPACE = ALPHABET_NO_SPACE + " "


def read_book_auto(filepath: str) -> str:
    """Читає файл, автоматично підбираючи кодування (utf-8 або cp1251)."""
    for enc in ("utf-8", "cp1251", "utf-8-sig"):
        try:
            with open(filepath, "r", encoding=enc) as f:
                data = f.read()
            # Перевіряємо, чи є в тексті достатньо кирилиці
            if len(re.findall(r"[а-яА-ЯёЁ]", data)) > 1000:
                print(f"Файл успішно прочитано у кодуванні: {enc}")
                return data
        except UnicodeDecodeError:
            continue

    with open(filepath, "r", encoding="cp1251", errors="ignore") as f:
        print("Файл прочитано у кодуванні: cp1251 (errors='ignore')")
        return f.read()


def normalize_text(raw_text: str) -> tuple[str, str]:
    """
    Правила нормалізації (п. 1):
    1. Нижній регістр.
    2. Заміна ё -> е, ъ -> ь.
    3. Усі символи, що не входять до алфавіту, замінюються на пробіл.
    4. Послідовності пробілів стискаються до одного пробілу.
    5. Для версії без пробілів усі пробіли вилучаються.
    """
    text = raw_text.lower()
    text = text.replace("ё", "е").replace("ъ", "ь")
    text = re.sub(f"[^{ALPHABET_NO_SPACE}]", " ", text)
    text_with_spaces = re.sub(r"\s+", " ", text).strip()
    text_without_spaces = text_with_spaces.replace(" ", "")
    return text_with_spaces, text_without_spaces


def entropy_from_counts(counts: Counter, n: int = 1) -> float:
    """Обчислення H_n = -(1/n) * sum(p * log2(p))."""
    total = sum(counts.values())
    if total == 0:
        return 0.0
    h = 0.0
    for c in counts.values():
        p = c / total
        if p > 0:
            h -= p * math.log2(p)
    return h / n


def get_bigrams(text: str, overlap: bool = True) -> Counter:
    """Підрахунок біграм з перекриттям (крок 1) або без перекриття (крок 2)."""
    step = 1 if overlap else 2
    end = len(text) - 1 if overlap else len(text) - (len(text) % 2)
    return Counter(text[i:i + 2] for i in range(0, end, step))


def save_csv(filename: str, counts: Counter, header_name: str):
    total = sum(counts.values())
    if total == 0:
        return
    with open(filename, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([header_name, "count", "frequency"])
        for item, count in counts.most_common():
            writer.writerow([repr(item), count, f"{count / total:.6f}"])


def analyze_text(label: str, text: str, alphabet_size: int, prefix: str):
    print(f"\n=== {label} (довжина: {len(text)}, |A| = {alphabet_size}) ===")
    char_counts = Counter(text)
    h0 = math.log2(alphabet_size)
    h1 = entropy_from_counts(char_counts, n=1)

    bi_overlap = get_bigrams(text, overlap=True)
    bi_nonoverlap = get_bigrams(text, overlap=False)
    h2_overlap = entropy_from_counts(bi_overlap, n=2)
    h2_nonoverlap = entropy_from_counts(bi_nonoverlap, n=2)

    save_csv(f"chars_{prefix}.csv", char_counts, "char")
    save_csv(f"bigrams_overlap_{prefix}.csv", bi_overlap, "bigram")
    save_csv(f"bigrams_nonoverlap_{prefix}.csv", bi_nonoverlap, "bigram")

    print(f"H0 = {h0:.5f} біт")
    print(f"H1 = {h1:.5f} біт | R(H1) = {1 - h1 / h0:.5f}")
    print(f"H2 (перекриття)     = {h2_overlap:.5f} біт | R(H2) = {1 - h2_overlap / h0:.5f}")
    print(f"H2 (без перекриття) = {h2_nonoverlap:.5f} біт | R(H2) = {1 - h2_nonoverlap / h0:.5f}")

    total_c = sum(char_counts.values())
    if total_c:
        print("Топ-5 символів:", [(repr(k), f"{v / total_c:.4f}") for k, v in char_counts.most_common(5)])

    total_bo = sum(bi_overlap.values())
    if total_bo:
        print("Топ-5 біграм (перекриття):", [(repr(k), f"{v / total_bo:.4f}") for k, v in bi_overlap.most_common(5)])

    total_bn = sum(bi_nonoverlap.values())
    if total_bn:
        print("Топ-5 біграм (без перекриття):", [(repr(k), f"{v / total_bn:.4f}") for k, v in bi_nonoverlap.most_common(5)])

    return h0, h1, h2_overlap, h2_nonoverlap


def experiment_3(natural_text: str, length: int = 100_000):
    print("\n=== РОЗДІЛ 3: Вплив розподілу символів на H1 ===")
    seq_a = natural_text[:length]  
    seq_b = "а" * length          
    rng = random.Random(42)
    seq_v = "".join(rng.choice(ALPHABET_NO_SPACE) for _ in range(length))  

    for name, seq in [("А (природний)", seq_a), ("Б (один символ)", seq_b), ("В (випадковий)", seq_v)]:
        h1 = entropy_from_counts(Counter(seq), n=1)
        print(f"Послідовність {name}: H1 = {h1:.5f} біт")


def experiment_4(length: int = 100_000):
    print("\n=== РОЗДІЛ 4: Залежності між символами (Г vs Д) ===")
    seq_d = "аб" * (length // 2) 
    chars = list(seq_d)
    rng = random.Random(42)
    rng.shuffle(chars)
    seq_g = "".join(chars)       

    for name, seq in [("Г (випадковий порядок)", seq_g), ("Д (періодична аб...)", seq_d)]:
        h1 = entropy_from_counts(Counter(seq), n=1)
        h2_ov = entropy_from_counts(get_bigrams(seq, overlap=True), n=2)
        h2_no = entropy_from_counts(get_bigrams(seq, overlap=False), n=2)
        print(f"Послідовність {name}: H1 = {h1:.5f}, H2(ov) = {h2_ov:.5f}, H2(non-ov) = {h2_no:.5f}")


def main():
    input_file = "book.txt"  
    raw = read_book_auto(input_file)

    text_sp, text_nosp = normalize_text(raw)

    with open("text_with_spaces.txt", "w", encoding="utf-8") as f:
        f.write(text_sp)
    with open("text_without_spaces.txt", "w", encoding="utf-8") as f:
        f.write(text_nosp)

    analyze_text("З ПРОБІЛАМИ", text_sp, len(ALPHABET_WITH_SPACE), "with_spaces")
    analyze_text("БЕЗ ПРОБІЛІВ", text_nosp, len(ALPHABET_NO_SPACE), "without_spaces")

    experiment_3(text_nosp)
    experiment_4()


if __name__ == "__main__":
    main()