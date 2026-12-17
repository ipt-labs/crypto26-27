from collections import Counter
from common import M

ALPHABETS = {
    "A": "абвгдежзийклмнопрстуфхцчшщьыэюя",
    "B": "абвгдежзийклмнопрстуфхцчшщыьэюя",
}

def load_and_clean(filepath: str) -> str:
    valid_chars = set(ALPHABETS["A"])
    with open(filepath, "r", encoding="utf-8") as f:
        raw = f.read().lower().replace("ё", "е").replace("ъ", "ь")
    return "".join(ch for ch in raw if ch in valid_chars)

def bigram_to_num(bg: str, alphabet: str) -> int:
    return alphabet.index(bg[0]) * M + alphabet.index(bg[1])

def num_to_bigram(num: int, alphabet: str) -> str:
    return alphabet[num // M] + alphabet[num % M]

def text_to_bigram_nums(text: str, alphabet: str) -> list[int]:
    limit = len(text) - (len(text) % 2)
    return [bigram_to_num(text[i:i + 2], alphabet) for i in range(0, limit, 2)]

def bigram_nums_to_text(nums: list[int], alphabet: str) -> str:
    return "".join(num_to_bigram(num, alphabet) for num in nums)

def top_non_overlapping_bigrams(text: str, n: int = 5) -> list[tuple[str, int, float]]:
    bigrams = [text[i:i + 2] for i in range(0, len(text) - 1, 2) if len(text[i:i + 2]) == 2]
    total = len(bigrams)
    counts = Counter(bigrams)
    return [(bg, cnt, cnt / total) for bg, cnt in counts.most_common(n)]