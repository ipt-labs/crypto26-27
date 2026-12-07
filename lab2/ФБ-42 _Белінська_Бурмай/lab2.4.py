from pathlib import Path
import argparse
import csv

ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
INDEX = {c: i for i, c in enumerate(ALPHABET)}
M = len(ALPHABET)


def read_letters(path):
    raw = path.read_text(encoding="utf-8-sig").lower()
    invalid = set(raw) - set(ALPHABET) - set(" \t\r\n\ufeff")
    if invalid:
        raise ValueError(f"Файл {path.name}: сторонні символи {sorted(invalid)}")
    text = "".join(c for c in raw if c in INDEX)
    if not text:
        raise ValueError(f"Файл {path.name} порожній.")
    return text


def decrypt(ciphertext, key):
    return "".join(ALPHABET[(INDEX[c] - INDEX[key[i % len(key)]]) % M]
                   for i, c in enumerate(ciphertext))


def main(cipher_path, key_path, position, replacement, output_dir):
    ciphertext = read_letters(cipher_path)
    key = read_letters(key_path)
    n, r = len(ciphertext), len(key)
    j = position - 1
    if not 0 <= j < r:
        raise ValueError(f"Позиція ключа має бути від 1 до {r}.")
    if len(replacement) != 1 or replacement not in INDEX:
        raise ValueError("Заміна має бути однією літерою заданого алфавіту.")
    if replacement == key[j]:
        raise ValueError("Новий символ має відрізнятися від початкового.")
    wrong_key = key[:j] + replacement + key[j + 1:]
    if sum(a != b for a, b in zip(key, wrong_key)) != 1:
        raise AssertionError("Потрібно змінити рівно один символ ключа.")

    # Прогноз створюється й записується ДО розшифрування неправильним ключем.
    predicted_positions = list(range(j, n, r))
    predicted_count = (n - 1 - j) // r + 1 if j < n else 0
    shift = (INDEX[key[j]] - INDEX[replacement]) % M
    signed_shift = shift if shift <= M // 2 else shift - M
    prediction = (
        "ПРОГНОЗ ДО ЕКСПЕРИМЕНТУ\n"
        f"Шифртекст: {cipher_path.name}, n={n}.\n"
        f"Правильний ключ: {key}; довжина r={r}.\n"
        f"Позиція ключа (від 1): {position}; заміна {key[j]} -> {replacement}.\n"
        f"Ключ із помилкою: {wrong_key}.\n"
        f"Позиції змін у тексті (від 1): {position}+t*{r}, t=0,1,..., доки позиція <= {n}.\n"
        f"Прогнозована кількість змін: {predicted_count}.\n"
        f"Прогнозована кількість незмінних літер: {n-predicted_count}.\n"
        f"Зсув пошкоджених літер: {signed_shift:+d} за модулем {M} (залишок {shift}).\n"
        "Інші позиції не зміняться. Накопичення помилки та її поширення на сусідні літери не буде.\n"
    )
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "prediction_before_experiment.txt").write_text(prediction, encoding="utf-8")
    print(prediction, flush=True)

    # Проведення експерименту після запису прогнозу.
    correct_text = decrypt(ciphertext, key)
    wrong_text = decrypt(ciphertext, wrong_key)
    actual_positions = [i for i, (a, b) in enumerate(zip(correct_text, wrong_text)) if a != b]
    positions_match = actual_positions == predicted_positions
    shifts_match = all((INDEX[wrong_text[i]] - INDEX[correct_text[i]]) % M == shift
                       for i in actual_positions)
    count_match = len(actual_positions) == predicted_count
    if not (positions_match and shifts_match and count_match):
        raise AssertionError("Експеримент не відповідає прогнозу: перевірте реалізацію.")

    (output_dir / "plaintext_correct.txt").write_text(correct_text, encoding="utf-8")
    (output_dir / "plaintext_wrong_key.txt").write_text(wrong_text, encoding="utf-8")
    (output_dir / "wrong_key.txt").write_text(wrong_key, encoding="utf-8")
    with (output_dir / "changed_positions.csv").open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream, delimiter=";")
        writer.writerow(["Позиція в тексті (від 1)", "Позиція ключа (від 1)",
                         "Правильна літера", "Помилкова літера", "Зсув mod 32"])
        for i in actual_positions:
            writer.writerow([i + 1, position, correct_text[i], wrong_text[i], shift])

    percentage = 100 * len(actual_positions) / n

    print("РЕЗУЛЬТАТ ЕКСПЕРИМЕНТУ")
    print(f"Змінено літер: {len(actual_positions)} із {n} ({percentage:.6f}%)")
    print(f"Незмінних літер: {n - len(actual_positions)}")
    print("Перші позиції помилок:", [i + 1 for i in actual_positions[:15]])
    print("Остання позиція помилки:", actual_positions[-1] + 1 if actual_positions else "немає")
    print(f"Позиції, кількість та зсув збіглися з прогнозом: {positions_match and shifts_match and count_match}")
    print(f"Результати збережено: {output_dir.resolve()}")


if __name__ == "__main__":
    base = Path(__file__).resolve().parent
    parser = argparse.ArgumentParser(description="КП2, завдання 4: помилка в одному символі ключа.")
    parser.add_argument("input", nargs="?", type=Path, default=base / "variant9.txt")
    parser.add_argument("--key-file", type=Path, default=base / "key.txt")
    parser.add_argument("--position", type=int, default=1, help="Позиція символу ключа від 1.")
    parser.add_argument("--replacement", default="г", help="Новий символ ключа.")
    parser.add_argument("--output", type=Path, default=base / "results_task4")
    args = parser.parse_args()
    main(args.input, args.key_file, args.position, args.replacement, args.output)
