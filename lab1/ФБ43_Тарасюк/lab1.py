import math
import re
import random
import csv
from collections import Counter
from pathlib import Path

BASE = Path(__file__).resolve().parent
ALPHABET = "абвгдеёжзийклмнопрстуфхцчшщъыьэюя"
random.seed(43)


def normalize(text):
    text = text.lower()
    text = re.sub(r"[^а-яё]+", " ", text)
    return text.strip()


def frequencies(text, n=1, step=1):
    return Counter(
        text[i:i+n]
        for i in range(0, len(text)-n+1, step)
    )


def entropy(counts, n=1):
    total = sum(counts.values())
    if total == 0:
        return 0.0
    return -sum(
        (c/total)*math.log2(c/total)
        for c in counts.values()
    ) / n


def save_table(counts, filename):
    total = sum(counts.values())
    with open(BASE / filename, "w",
              encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["Symbol", "Count", "Frequency"])
        for symbol, count in counts.most_common():
            writer.writerow([symbol, count, count/total])


def analyze(text, name, alphabet_size):
    h0 = math.log2(alphabet_size)
    mono = frequencies(text)
    overlap = frequencies(text, 2, 1)
    nonoverlap = frequencies(text, 2, 2)

    h1 = entropy(mono)
    h2a = entropy(overlap, 2)
    h2b = entropy(nonoverlap, 2)

    print("\n---", name, "---")
    print("Length:", len(text))
    print("H0 =", round(h0, 6))
    print("H1 =", round(h1, 6))
    print("H2 overlapping =", round(h2a, 6))
    print("H2 non-overlapping =", round(h2b, 6))
    print("R1 =", round(1-h1/h0, 6))
    print("R2 overlapping =", round(1-h2a/h0, 6))
    print("R2 non-overlapping =", round(1-h2b/h0, 6))

    for label, counts in [
        ("Top symbols", mono),
        ("Top overlapping bigrams", overlap),
        ("Top non-overlapping bigrams", nonoverlap)
    ]:
        total = sum(counts.values())
        print(label)
        for symbol, count in counts.most_common(5):
            print(repr(symbol), count,
                  round(count/total, 6))

    save_table(mono, name + "_symbols.csv")
    save_table(overlap, name + "_overlap.csv")
    save_table(nonoverlap, name + "_nonoverlap.csv")


raw = (BASE / "text.txt").read_text(encoding="utf-8-sig")
text = normalize(raw)
no_spaces = text.replace(" ", "")

print("Original file size:", (BASE / "text.txt").stat().st_size)

analyze(text, "with_spaces", 34)
analyze(no_spaces, "without_spaces", 33)

print("\n--- Experiment 3 ---")

N = 100000
A = no_spaces[:N]
B = "а" * len(A)
C = "".join(random.choices(ALPHABET, k=len(A)))

for name, seq in [("A", A), ("B", B), ("C", C)]:
    print(name, "H1 =", round(entropy(frequencies(seq)), 6))

print("\n--- Experiment 4 ---")

D = "аб" * 50000
symbols = list(D)
random.shuffle(symbols)
G = "".join(symbols)

for name, seq in [("G", G), ("D", D)]:
    print(name)
    print("H1 =", round(entropy(frequencies(seq)), 6))
    print("H2 overlapping =",
          round(entropy(frequencies(seq, 2, 1), 2), 6))
    print("H2 non-overlapping =",
          round(entropy(frequencies(seq, 2, 2), 2), 6))

print("\nAnalysis completed successfully.")
