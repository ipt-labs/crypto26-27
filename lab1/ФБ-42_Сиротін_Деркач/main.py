
import re
from pathlib import Path

# Зчитування тексту
text = Path("text.txt").read_text(encoding="utf-8")

# Перевірка розміру файлу
size = Path("text.txt").stat().st_size
print("Розмір файлу:", size, "байт")

# Переведення у нижній регістр
text = text.lower()

# Заміна сторонніх символів пробілами
text = re.sub(r"[^а-яё]", " ", text)

# Видалення зайвих пробілів
text = re.sub(r" +", " ", text).strip()

# Створення тексту без пробілів
text_without_spaces = text.replace(" ", "")

# Збереження оброблених текстів
Path("text_with_spaces.txt").write_text(text, encoding="utf-8")
Path("text_without_spaces.txt").write_text(
    text_without_spaces, encoding="utf-8"
)

print("Символів з пробілами:", len(text))
print("Символів без пробілів:", len(text_without_spaces))
print("Обробку завершено!")


from collections import Counter
from math import log2
import csv

# Розрахунок ентропії на символ
def entropy(counts, n=1):
    total = sum(counts.values())
    if total == 0:
        return 0

    return -sum(
        (count / total) * log2(count / total)
        for count in counts.values()
    ) / n


# Підрахунок біграм
def bigrams(data, step):
    return Counter(
        data[i:i+2]
        for i in range(0, len(data) - 1, step)
    )


# Збереження таблиці частот
def save_table(filename, counts):
    total = sum(counts.values())

    with open(filename, "w", encoding="utf-8-sig",
              newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["Символ", "Кількість", "Частота"])

        for symbol, count in counts.most_common():
            writer.writerow([
                symbol.replace(" ", "_"),
                count,
                count / total
            ])


# Аналіз тексту
def analyze(data, name):
    symbols = Counter(data)
    pairs_overlap = bigrams(data, 1)
    pairs_no_overlap = bigrams(data, 2)

    print("\n---", name, "---")

    print("H1:", round(entropy(symbols), 6))
    print("H2 з перетином:",
          round(entropy(pairs_overlap, 2), 6))
    print("H2 без перетину:",
          round(entropy(pairs_no_overlap, 2), 6))

    print("Топ-5 символів:",
          symbols.most_common(5))
    print("Топ-5 біграм з перетином:",
          pairs_overlap.most_common(5))
    print("Топ-5 біграм без перетину:",
          pairs_no_overlap.most_common(5))

    save_table(name + "_symbols.csv", symbols)
    save_table(name + "_overlap.csv", pairs_overlap)
    save_table(name + "_no_overlap.csv", pairs_no_overlap)


analyze(text, "with_spaces")
analyze(text_without_spaces, "without_spaces")


import random

# Пункт 3
print("\n=== ПУНКТ 3 ===")

random.seed(42)

alphabet = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"

length = 100000

# А — природний текст
A = text_without_spaces[:length]

# Б — повторення однієї букви
B = "а" * len(A)

# В — випадкова послідовність
C = "".join(random.choices(alphabet, k=len(A)))

# Розрахунок ентропії
print("А - природний текст:", entropy(Counter(A)))
print("Б - повторення букви:", entropy(Counter(B)))
print("В - випадковий текст:", entropy(Counter(C)))

# Пункт 4
print("\n=== ПУНКТ 4 ===")

# Д — періодична послідовність
D = "аб" * 50000

# Г — випадковий порядок тих самих символів
G_list = list(D)
random.shuffle(G_list)
G = "".join(G_list)

# Аналіз послідовностей
for name, sequence in [
    ("Г - випадкова", G),
    ("Д - періодична", D)
]:
    print("\n", name)
    print("Кількість символів:", len(sequence))
    print("Частоти:", Counter(sequence))

    print("H1:",
          round(entropy(Counter(sequence)), 6))

    print("H2 з перетином:",
          round(entropy(bigrams(sequence, 1), 2), 6))

    print("H2 без перетину:",
          round(entropy(bigrams(sequence, 2), 2), 6))
