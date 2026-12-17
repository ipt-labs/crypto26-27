import math
import random
import re
from collections import Counter

ALPHABET_NO_SPACE = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
ALPHABET_WITH_SPACE = ALPHABET_NO_SPACE + " "


def read_text_auto(filepath: str) -> str:
    for enc in ("utf-8", "cp1251", "cp866"):
        try:
            with open(filepath, "r", encoding=enc) as file:
                return file.read()
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Не вдалося визначити кодування файлу {filepath}")


def preprocess_text(raw_text: str) -> tuple[str, str]:
    text = raw_text.lower().replace("ё", "е")
    text = re.sub(rf"[^{ALPHABET_NO_SPACE}]+", " ", text).strip()
    text_with_spaces = re.sub(r"\s+", " ", text)
    text_without_spaces = text_with_spaces.replace(" ", "")
    return text_with_spaces, text_without_spaces


def calc_char_frequencies(text: str) -> dict[str, float]:
    total = len(text)
    counts = Counter(text)
    return {char: count / total for char, count in counts.most_common()}


def calc_bigram_frequencies(text: str, step: int = 1) -> dict[str, float]:
    bigrams = [text[i:i + 2] for i in range(0, len(text) - 1, step)]
    total = len(bigrams)
    counts = Counter(bigrams)
    return {bg: count / total for bg, count in counts.most_common()}


def calc_entropy(freqs: dict[str, float], n: int = 1) -> float:
    entropy = -sum(p * math.log2(p) for p in freqs.values() if p > 0)
    return 0.0 if entropy == 0 else entropy / n


def analyze_text(label: str, text: str, alphabet_size: int) -> None:
    char_freqs = calc_char_frequencies(text)
    bg_overlap = calc_bigram_frequencies(text, step=1)
    bg_non_overlap = calc_bigram_frequencies(text, step=2)

    h1 = calc_entropy(char_freqs, n=1)
    h2_overlap = calc_entropy(bg_overlap, n=2)
    h2_non_overlap = calc_entropy(bg_non_overlap, n=2)
    h0 = math.log2(alphabet_size)

    print(f"=== {label} (довжина: {len(text)}, алфавіт: {alphabet_size}, H0 = {h0:.4f}) ===")
    print(f"H1 = {h1:.6f} | R(H1) = {1 - h1 / h0:.6f}")
    print(f"H2 (перетинаються)    = {h2_overlap:.6f} | R(H2) = {1 - h2_overlap / h0:.6f}")
    print(f"H2 (не перетинаються) = {h2_non_overlap:.6f} | R(H2) = {1 - h2_non_overlap / h0:.6f}")

    print("Топ-5 символів:")
    for ch, freq in list(char_freqs.items())[:5]:
        display_ch = "' '" if ch == " " else ch
        print(f"  {display_ch}: {freq:.6f}")

    print("Топ-5 біграм (перетинаються):")
    for bg, freq in list(bg_overlap.items())[:5]:
        print(f"  '{bg}': {freq:.6f}")

    print("Топ-5 біграм (не перетинаються):")
    for bg, freq in list(bg_non_overlap.items())[:5]:
        print(f"  '{bg}': {freq:.6f}")
    print()


def run_experiments(text_without_spaces: str) -> None:
    random.seed(42)
    length = 100000

    seq_a = text_without_spaces[:length]
    seq_b = "а" * length
    seq_v = "".join(random.choices(ALPHABET_NO_SPACE, k=length))

    print("=== Розділ 3: Вплив розподілу символів (A, Б, В) ===")
    print(f"H1 (А - природний текст):        {calc_entropy(calc_char_frequencies(seq_a), 1):.6f}")
    print(f"H1 (Б - один символ):            {calc_entropy(calc_char_frequencies(seq_b), 1):.6f}")
    print(f"H1 (В - випадкова рівноймовірна): {calc_entropy(calc_char_frequencies(seq_v), 1):.6f}")
    print()

    seq_d = "аб" * (length // 2)
    chars_g = list(seq_d)
    random.shuffle(chars_g)
    seq_g = "".join(chars_g)

    print("=== Розділ 4: Залежності між символами (Г, Д) ===")
    for name, seq in [("Г (випадковий порядок)", seq_g), ("Д (періодична 'абаб...')", seq_d)]:
        h1 = calc_entropy(calc_char_frequencies(seq), 1)
        h2_ov = calc_entropy(calc_bigram_frequencies(seq, 1), 2)
        h2_nov = calc_entropy(calc_bigram_frequencies(seq, 2), 2)
        print(f"{name}: H1 = {h1:.6f} | H2(перет.) = {h2_ov:.6f} | H2(не перет.) = {h2_nov:.6f}")
    print()


def main() -> None:
    raw_text = read_text_auto("text.txt")
    text_with_spaces, text_without_spaces = preprocess_text(raw_text)

    analyze_text("Текст З пробілами", text_with_spaces, len(ALPHABET_WITH_SPACE))
    analyze_text("Текст БЕЗ пробілів", text_without_spaces, len(ALPHABET_NO_SPACE))
    run_experiments(text_without_spaces)


if __name__ == "__main__":
    main()