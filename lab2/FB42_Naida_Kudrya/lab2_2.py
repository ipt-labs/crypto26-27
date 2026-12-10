from collections import Counter

ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
M = len(ALPHABET)
CHAR_TO_IDX = {ch: i for i, ch in enumerate(ALPHABET)}


def clean_text(raw_text: str) -> str:
    text = raw_text.lower().replace("ё", "е")
    return "".join(ch for ch in text if ch in CHAR_TO_IDX)


def index_of_coincidence(text: str) -> float:
    n = len(text)
    if n < 2:
        return 0.0
    counts = Counter(text)
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def avg_block_ic(ciphertext: str, r: int) -> float:
    blocks = [ciphertext[j::r] for j in range(r)]
    return sum(index_of_coincidence(b) for b in blocks) / r


def coincidence_stat_dr(ciphertext: str, r: int) -> int:
    n = len(ciphertext)
    return sum(1 for i in range(n - r) if ciphertext[i] == ciphertext[i + r])


if __name__ == "__main__":
    with open("variant8.txt", "r", encoding="utf-8") as f:
        ct = clean_text(f.read())

    print(f"Довжина шифртексту Варіанта 8: {len(ct)} символів\n")
    print(f"{'r':<4} | {'Avg I(Y_j)':<12} | {'D_r':<8} | {'D_r / (n-r)':<12}")
    print("-" * 44)

    for r in range(2, 36):
        ic_val = avg_block_ic(ct, r)
        dr_val = coincidence_stat_dr(ct, r)
        dr_norm = dr_val / (len(ct) - r)
        mark = "  <-- ПІК" if ic_val > 0.048 else ""
        print(f"{r:<4} | {ic_val:<12.6f} | {dr_val:<8} | {dr_norm:<12.6f}{mark}")