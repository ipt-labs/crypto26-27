from collections import Counter

ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
M = len(ALPHABET)
CHAR_TO_IDX = {ch: i for i, ch in enumerate(ALPHABET)}
IDX_TO_CHAR = {i: ch for i, ch in enumerate(ALPHABET)}

MOST_COMMON_RU = "о"


def read_text_file(filename: str) -> str:
  try:
    with open(filename, "r", encoding="utf-8") as f:
      return f.read()
  except UnicodeDecodeError:
    with open(filename, "r", encoding="cp1251") as f:
      return f.read()


def clean_text(text: str) -> str:
  text = text.lower().replace("ё", "е")
  return "".join(ch for ch in text if ch in CHAR_TO_IDX)


def vigenere_encrypt(text: str, key: str) -> str:
  key_idx = [CHAR_TO_IDX[k] for k in key]
  r = len(key_idx)
  res = []
  for i, ch in enumerate(text):
    y = (CHAR_TO_IDX[ch] + key_idx[i % r]) % M
    res.append(IDX_TO_CHAR[y])
  return "".join(res)


def vigenere_decrypt(cipher: str, key: str) -> str:
  key_idx = [CHAR_TO_IDX[k] for k in key]
  r = len(key_idx)
  res = []
  for i, ch in enumerate(cipher):
    x = (CHAR_TO_IDX[ch] - key_idx[i % r]) % M
    res.append(IDX_TO_CHAR[x])
  return "".join(res)


def index_of_coincidence(text: str) -> float:
  n = len(text)
  if n < 2:
    return 0.0
  counts = Counter(text)
  return sum(c * (c - 1) for c in counts.values()) / (n * (n - 1))


def avg_ioc_for_period(cipher: str, r: int) -> float:
  iocs = []
  for i in range(r):
    block = cipher[i::r]
    iocs.append(index_of_coincidence(block))
  return sum(iocs) / r


def d_statistic(cipher: str, r: int) -> int:
  return sum(1 for i in range(len(cipher) - r) if cipher[i] == cipher[i + r])


def guess_key(cipher: str, r: int, target_char: str = MOST_COMMON_RU):
  target_idx = CHAR_TO_IDX[target_char]
  key_chars = []
  details = []

  for i in range(r):
    block = cipher[i::r]
    counts = Counter(block)
    top3 = counts.most_common(3)
    y_star = top3[0][0]
    k_idx = (CHAR_TO_IDX[y_star] - target_idx) % M
    k_char = IDX_TO_CHAR[k_idx]
    key_chars.append(k_char)
    details.append((i, len(block), top3, k_char))

  return "".join(key_chars), details


def main():
  # ЧАСТИНА 1: Дослідження шифру Віженера на власному тексті (2-3 КБ)
  print("=" * 70)
  print("ЧАСТИНА 1. Індекс відповідності для різних довжин ключа")
  print("=" * 70)

  try:
    open_text = clean_text(read_text_file("open_text.txt"))
  except FileNotFoundError:
    print(
        "[!] Файл open_text.txt не знайдено. Створи його і запусти скрипт знову."
    )
    return

  print(f"Довжина очищеного відкритого тексту: {len(open_text)} символів")
  print(
      f"Індекс відповідності відкритого тексту (r=1): {index_of_coincidence(open_text):.6f}"
  )
  print(f"Теоретичний для рівноймовірного алфавіту (1/32): {1/M:.6f}\n")

  test_keys = [
      "ок",
      "мир",
      "ключ",
      "шифры",
      "криптография",
  ]

  print(f"{'Ключ':<20} {'Довжина r':<10} {'Індекс I(Y)':<15}")
  print("-" * 45)
  for k in test_keys:
    k_clean = clean_text(k)
    ct = vigenere_encrypt(open_text, k_clean)
    ioc = index_of_coincidence(ct)
    print(f"{k_clean:<20} {len(k_clean):<10} {ioc:.6f}")

  # ЧАСТИНА 2: Криптоаналіз шифртексту Варіанта 3 (пошук періоду r)
  print("\n" + "=" * 70)
  print("ЧАСТИНА 2. Пошук довжини ключа (r = 2..30) для Варіанта 3")
  print("=" * 70)

  try:
    cipher = clean_text(read_text_file("ciphertext.txt"))
  except FileNotFoundError:
    print(
        "[!] Файл ciphertext.txt не знайдено. Скопіюй туди текст Варіанта 3."
    )
    return

  print(f"Довжина шифртексту Варіанта 3: {len(cipher)} символів")
  print(f"Індекс відповідності всього ШТ: {index_of_coincidence(cipher):.6f}\n")

  print(f"{'r':<4} {'Середній I(r)':<16} {'D_r (збіги)':<12}")
  print("-" * 35)
  results = []
  for r in range(2, 31):
    avg_i = avg_ioc_for_period(cipher, r)
    dr = d_statistic(cipher, r)
    results.append((r, avg_i, dr))
    print(f"{r:<4} {avg_i:<16.6f} {dr:<12}")

  best_by_ioc = max(results, key=lambda x: x[1])
  best_by_dr = max(results, key=lambda x: x[2])
  print(
      f"\nНайбільший середній I(r): r = {best_by_ioc[0]} (I = {best_by_ioc[1]:.6f})"
  )
  print(
      f"Найбільше значення D_r:   r = {best_by_dr[0]} (D_r = {best_by_dr[2]})"
  )

  # ЧАСТИНА 3: Відновлення ключа та розшифрування
  print("\n" + "=" * 70)
  print("ЧАСТИНА 3. Відновлення ключа (за найчастішою літерою 'о')")
  print("=" * 70)

  chosen_r = best_by_ioc[0]
  guessed_key, details = guess_key(cipher, chosen_r, target_char="о")

  print(f"Обраний період: r = {chosen_r}")
  print(
      f"{'Блок':<6} {'Довж.':<7} {'Топ-3 літери в блоці':<32} {'Літера ключа'}"
  )
  print("-" * 60)
  for idx, blen, top3, k_ch in details:
    top3_str = ", ".join(f"'{ch}':{cnt}" for ch, cnt in top3)
    print(f"Y_{idx:<4} {blen:<7} {top3_str:<32} '{k_ch}'")

  print(f"\nАвтоматично відновлений ключ: {guessed_key}")
  print(
      "(Якщо якесь слово-ключ виглядає з 1-2 помилками, виправ їх у змінній final_key нижче)"
  )

  final_key = "экомаятникфуко"
  decrypted = vigenere_decrypt(cipher, final_key)

  print(
      f"\nФрагмент розшифрованого тексту (ключ = '{final_key}', перші 300 символів):"
  )
  print(decrypted[:300])

  with open("decrypted_text.txt", "w", encoding="utf-8") as f:
    f.write(decrypted)

  # ЧАСТИНА 4: Дослідження впливу помилки в одному символі ключа
  print("\n" + "=" * 70)
  print("ЧАСТИНА 4. Експеримент із помилкою в 1 символі ключа")
  print("=" * 70)

  bad_char = IDX_TO_CHAR[(CHAR_TO_IDX[final_key[0]] + 1) % M]
  bad_key = bad_char + final_key[1:]
  bad_decrypted = vigenere_decrypt(cipher, bad_key)

  print(f"Правильний ключ:  {final_key}")
  print(
      f"Змінений ключ:    {bad_key} (замінено 1-й символ '{final_key[0]}' -> '{bad_char}')"
  )
  print("\nПерші 200 символів із ПОМИЛКОВИМ ключем:")
  print(bad_decrypted[:200])

  diff_positions = [i for i in range(len(decrypted)) if decrypted[i] != bad_decrypted[i]]
  print(f"\nКількість змінених символів: {len(diff_positions)} з {len(decrypted)} "
        f"({len(diff_positions)/len(decrypted)*100:.2f}%)")
  print(f"Перші 10 позицій змін (крок має дорівнювати r={len(final_key)}): {diff_positions[:10]}")


if __name__ == "__main__":
  main()
