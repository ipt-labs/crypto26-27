ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
M = len(ALPHABET)
CHAR_TO_IDX = {ch: i for i, ch in enumerate(ALPHABET)}
IDX_TO_CHAR = {i: ch for i, ch in enumerate(ALPHABET)}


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
    with open("key8.txt", "r", encoding="utf-8") as f:
        good_key = clean_text(f.read())

    r = len(good_key)
    err_pos = 0
    bad_char = IDX_TO_CHAR[(CHAR_TO_IDX[good_key[err_pos]] + 1) % M]
    bad_key = bad_char + good_key[1:]

    pt_good = vigenere_decrypt(ct, good_key)
    pt_bad = vigenere_decrypt(ct, bad_key)

    diff_indices = [i for i in range(len(pt_good)) if pt_good[i] != pt_bad[i]]

    print(f"Правильний ключ: {good_key} (r = {r})")
    print(f"Ключ з помилкою: {bad_key} (змінено символ на позиції {err_pos})\n")
    print(f"Усього символів у тексті: {len(pt_good)}")
    print(f"Кількість змінених символів: {len(diff_indices)} ({len(diff_indices)/len(pt_good)*100:.2f}%)")
    print(f"Теоретична частка 1/r: {1/r*100:.2f}%")
    print(f"Перші 10 індексів з помилками: {diff_indices[:10]}\n")

    print("Порівняння перших 120 символів:")
    print(f"Оригінал: {pt_good[:120]}")
    print(f"З помилк: {pt_bad[:120]}")