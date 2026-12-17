# Підключаємо Counter для швидкого підрахунку кількості появ кожної літери
from collections import Counter

# Російський алфавіт без літери «ё» (за методичкою m = 32 символи)
ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
M = len(ALPHABET)
# Словник для переведення літери у її числовий індекс від 0 до 31
CHAR_TO_IDX = {ch: i for i, ch in enumerate(ALPHABET)}

# Еталонні частоти літер російської мови для точного відновлення ключа
RU_FREQS = {
    "о": 0.1097, "е": 0.0845, "а": 0.0801, "и": 0.0735, "н": 0.0670,
    "т": 0.0626, "с": 0.0547, "р": 0.0473, "в": 0.0454, "л": 0.0440,
    "к": 0.0349, "м": 0.0321, "д": 0.0298, "п": 0.0281, "у": 0.0262,
    "я": 0.0201, "ы": 0.0190, "ь": 0.0174, "г": 0.0170, "з": 0.0165,
    "б": 0.0159, "ч": 0.0144, "й": 0.0121, "х": 0.0097, "ж": 0.0094,
    "ш": 0.0073, "ю": 0.0064, "ц": 0.0048, "щ": 0.0036, "э": 0.0032,
    "ф": 0.0026, "ъ": 0.0004
}


# Читаємо файл із автоматичним підбором кодування (utf-8, cp1251, cp866)
def read_text_auto(filepath: str) -> str:
    for enc in ("utf-8", "cp1251", "cp866"):
        try:
            with open(filepath, "r", encoding=enc) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
    raise ValueError(f"Не вдалося визначити кодування файлу {filepath}")


# Приводимо текст до нижнього регістру, міняємо «ё» на «е» та прибираємо зайве
def clean_text(raw: str) -> str:
    raw = raw.lower().replace("ё", "е")
    return "".join(ch for ch in raw if ch in CHAR_TO_IDX)


# Шифрування шифром Віженера: y_i = (x_i + k_{i mod r}) mod 32
def vigenere_encrypt(text: str, key: str) -> str:
    r = len(key)
    return "".join(
        ALPHABET[(CHAR_TO_IDX[ch] + CHAR_TO_IDX[key[i % r]]) % M]
        for i, ch in enumerate(text)
    )


# Розшифрування шифру Віженера: x_i = (y_i - k_{i mod r}) mod 32
def vigenere_decrypt(text: str, key: str) -> str:
    r = len(key)
    return "".join(
        ALPHABET[(CHAR_TO_IDX[ch] - CHAR_TO_IDX[key[i % r]]) % M]
        for i, ch in enumerate(text)
    )


# Обчислення індексу відповідності тексту I(Y)
def index_of_coincidence(text: str) -> float:
    n = len(text)
    if n < 2:
        return 0.0
    counts = Counter(text)
    return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


# Розбиття шифртексту на r блоків (кожен блок зашифрований шифром Цезаря)
def split_blocks(text: str, r: int) -> list[str]:
    return [text[i::r] for i in range(r)]


# Середній індекс відповідності по всіх r блоках
def avg_block_ic(text: str, r: int) -> float:
    blocks = split_blocks(text, r)
    return sum(index_of_coincidence(b) for b in blocks) / r


# Підрахунок статистики співпадінь символів на відстані r (метод Кронекера D_r)
def kronecker_dr(text: str, r: int) -> int:
    return sum(1 for i in range(len(text) - r) if text[i] == text[i + r])


# Пошук ключа за найчастішою літерою в кожному блоці (припускаємо, що це «о»)
def guess_key_by_max_char(text: str, r: int, target_char: str = "о") -> str:
    target_idx = CHAR_TO_IDX[target_char]
    key = []
    for block in split_blocks(text, r):
        most_common = Counter(block).most_common(1)[0][0]
        shift = (CHAR_TO_IDX[most_common] - target_idx) % M
        key.append(ALPHABET[shift])
    return "".join(key)


# Точний пошук ключа за кореляцією частот блоку з еталонними частотами мови
def guess_key_by_correlation(text: str, r: int) -> str:
    key = []
    for block in split_blocks(text, r):
        counts = Counter(block)
        n = len(block)
        best_shift = 0
        best_score = -1.0
        # Перебираємо всі 32 можливі зсуви шифру Цезаря
        for shift in range(M):
            score = sum(
                (counts[ALPHABET[(CHAR_TO_IDX[ch] + shift) % M]] / n) * RU_FREQS[ch]
                for ch in ALPHABET
            )
            if score > best_score:
                best_score = score
                best_shift = shift
        key.append(ALPHABET[best_shift])
    return "".join(key)


def main() -> None:
    # 1. Дослідження індексу відповідності на власному відкритому тексті (2-3 КБ)
    pt = clean_text(read_text_auto("plaintext.txt"))
    print(f"=== Завдання 1: Індекс відповідності (довжина ВТ: {len(pt)}) ===")
    print(f"Відкритий текст: I = {index_of_coincidence(pt):.6f}")

    test_keys = ["да", "мир", "ключ", "шифрв", "криптографиясила"]
    for k in test_keys:
        ct_test = vigenere_encrypt(pt, k)
        print(f"r = {len(k):2d} (ключ '{k}'): I = {index_of_coincidence(ct_test):.6f}")

    # 2. Визначення періоду ключа r (до 30) для шифртексту Варіанту 10
    ct = clean_text(read_text_auto("ciphertext.txt"))
    print(f"\n=== Завдання 2: Пошук періоду r для Варіанту 10 (довжина ШТ: {len(ct)}) ===")
    print(f"Загальний I(Y) шифртексту = {index_of_coincidence(ct):.6f}\n")
    print(f"{'r':>2} | {'Avg I(Y_i)':>10} | {'D_r':>6}")
    print("-" * 24)

    ic_by_r = {}
    for r in range(2, 31):
        ic_val = avg_block_ic(ct, r)
        dr_val = kronecker_dr(ct, r)
        ic_by_r[r] = ic_val
        print(f"{r:2d} | {ic_val:10.6f} | {dr_val:6d}")

    best_r = next((r for r in range(2, 31) if ic_by_r[r] > 0.048), max(ic_by_r, key=ic_by_r.get))
    print(f"\nНайімовірніший період ключа: r = {best_r} (Avg I = {ic_by_r[best_r]:.6f})")

    # Перевірка альтернативних кандидатів на довжину ключа (14, 16 та кратне 30)
    print("\n=== Перевірка альтернативних кандидатів на довжину ключа ===")
    for cand_r in [14, 16, 30]:
        cand_key = guess_key_by_correlation(ct, cand_r)
        cand_dec = vigenere_decrypt(ct, cand_key)
        print(f"r = {cand_r:2d} (Avg I = {ic_by_r[cand_r]:.6f}) -> '{cand_key}' -> {cand_dec[:65]}")

    # 3. Відновлення ключа та розшифрування тексту
    key_o = guess_key_by_max_char(ct, best_r, "о")
    key_corr = guess_key_by_correlation(ct, best_r)
    print(f"\n=== Завдання 3: Відновлення ключа (r = {best_r}) ===")
    print(f"Ключ за найчастішою літерою ('о'): {key_o}")
    print(f"Ключ за кореляцією частот:         {key_corr}")

    decrypted = vigenere_decrypt(ct, key_corr)
    print(f"\nПерші 400 символів розшифрованого тексту:\n{decrypted[:400]}")

    # 4. Дослідження впливу помилки в одному символі ключа
    wrong_char = ALPHABET[(CHAR_TO_IDX[key_corr[0]] + 1) % M]
    broken_key = wrong_char + key_corr[1:]
    broken_dec = vigenere_decrypt(ct, broken_key)
    print(f"\n=== Завдання 4: Помилка в 1-му символі ключа ('{key_corr[0]}' -> '{wrong_char}') ===")
    print(f"Спотворений ключ: {broken_key}")
    print(f"Перші 200 символів:\n{broken_dec[:200]}")


if __name__ == "__main__":
    main()