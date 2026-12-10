from collections import Counter

ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
M = len(ALPHABET)
CHAR_TO_IDX = {ch: i for i, ch in enumerate(ALPHABET)}
IDX_TO_CHAR = {i: ch for i, ch in enumerate(ALPHABET)}

FREQ_RU = ["о", "е", "а", "и", "н", "т"]


def clean_text(raw_text: str) -> str:
    text = raw_text.lower().replace("ё", "е")
    return "".join(ch for ch in text if ch in CHAR_TO_IDX)


def vigenere_decrypt(ciphertext: str, key: str) -> str:
    ct = clean_text(ciphertext)
    k = clean_text(key)
    r = len(k)
    return "".join(
        IDX_TO_CHAR[(CHAR_TO_IDX[ch] - CHAR_TO_IDX[k[i % r]]) % M]
        for i, ch in enumerate(ct)
    )


if __name__ == "__main__":
    with open("variant8.txt", "r", encoding="utf-8") as f:
        ct = clean_text(f.read())

    r = int(input("Введи знайдену довжину ключа r із Кроку 2: ").strip())

    print(f"\n{'Блок':<6} | {'Топ-3 літери в блоці (кількість)':<34} | {'Кандидати ключа (x* = о, е, а, и)'}")
    print("-" * 82)

    initial_key = []
    for j in range(r):
        block = ct[j::r]
        counts = Counter(block)
        top3 = counts.most_common(3)
        top3_str = ", ".join(f"'{ch}' ({cnt})" for ch, cnt in top3)

        y_star = top3[0][0]
        y_idx = CHAR_TO_IDX[y_star]

        candidates = [
            f"{x_ch}->'{IDX_TO_CHAR[(y_idx - CHAR_TO_IDX[x_ch]) % M]}'"
            for x_ch in FREQ_RU[:4]
        ]
        k_best = IDX_TO_CHAR[(y_idx - CHAR_TO_IDX["о"]) % M]
        initial_key.append(k_best)

        print(f"Y_{j:<4} | {top3_str:<34} | {', '.join(candidates)}")

    guessed_key = "".join(initial_key)
    print(f"\nАвтоматично відновлений ключ (за x* = 'о'): {guessed_key}")
    print("Початок розшифрованого тексту:")
    print(vigenere_decrypt(ct, guessed_key)[:180])

    final_key = input("\nВведи виправлений змістовний ключ (або Enter, якщо все вірно): ").strip()
    if not final_key:
        final_key = guessed_key
    else:
        final_key = clean_text(final_key)

    decrypted = vigenere_decrypt(ct, final_key)
    print(f"\nФінальний ключ: {final_key}")
    print("Розшифрований текст (перші 400 символів):")
    print(decrypted[:400])

    with open("variant8_decrypted.txt", "w", encoding="utf-8") as f:
        f.write(decrypted)
    with open("key8.txt", "w", encoding="utf-8") as f:
        f.write(final_key)
    print("\nПовний текст збережено у variant8_decrypted.txt, ключ — у key8.txt.")