from collections import Counter

ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
M = len(ALPHABET)  # 32
CHAR_TO_IDX = {ch: i for i, ch in enumerate(ALPHABET)}
IDX_TO_CHAR = {i: ch for i, ch in enumerate(ALPHABET)}


def clean_text(raw_text: str) -> str:
    """Залишає тільки 32 малі літери російського алфавіту («ё» -> «е»)."""
    text = raw_text.lower().replace("ё", "е")
    return "".join(ch for ch in text if ch in CHAR_TO_IDX)


def vigenere_encrypt(plaintext: str, key: str) -> str:
    """Шифрування Віженера: y_i = (x_i + k_{i mod r}) mod 32."""
    pt = clean_text(plaintext)
    k = clean_text(key)
    r = len(k)
    res = []
    for i, ch in enumerate(pt):
        x = CHAR_TO_IDX[ch]
        shift = CHAR_TO_IDX[k[i % r]]
        res.append(IDX_TO_CHAR[(x + shift) % M])
    return "".join(res)


def vigenere_decrypt(ciphertext: str, key: str) -> str:
    """Розшифрування Віженера: x_i = (y_i - k_{i mod r}) mod 32."""
    ct = clean_text(ciphertext)
    k = clean_text(key)
    r = len(k)
    res = []
    for i, ch in enumerate(ct):
        y = CHAR_TO_IDX[ch]
        shift = CHAR_TO_IDX[k[i % r]]
        res.append(IDX_TO_CHAR[(y - shift) % M])
    return "".join(res)


def index_of_coincidence(text: str) -> float:
    """Обчислення індексу відповідності I(Y)."""
    n = len(text)
    if n < 2:
        return 0.0
    counts = Counter(text)
    numerator = sum(cnt * (cnt - 1) for cnt in counts.values())
    return numerator / (n * (n - 1))


if __name__ == "__main__":
    with open("text.TXT", "r", encoding="utf-8") as f:
        raw = f.read()

    pt = clean_text(raw)
    print(f"Довжина очищеного ВТ: {len(pt)} символів")
    if len(pt) < 2000:
        print("УВАГА: бажано додати ще тексту, щоб було 2000-3000 символів.\n")

    keys = [
        "да",
        "код",
        "шифр",
        "гамма",
        "криптография",  
    ]

    ic_pt = index_of_coincidence(pt)
    print(f"{'Текст / Ключ':<22} | {'r':<4} | {'I(Y)':<10}")
    print("-" * 42)
    print(f"{'Відкритий текст':<22} | {'-':<4} | {ic_pt:.6f}")

    for k in keys:
        ct = vigenere_encrypt(pt, k)
        assert vigenere_decrypt(ct, k) == pt
        ic_ct = index_of_coincidence(ct)
        print(f"{k:<22} | {len(k):<4} | {ic_ct:.6f}")

    print(f"\nТеоретичний індекс для рівноімовірного алфавіту (1/32): {1/M:.6f}")