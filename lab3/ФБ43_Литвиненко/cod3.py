from collections import Counter
from math import gcd
from pathlib import Path

ALPHABET = "абвгдежзийклмнопрстуфхцчшщьыэюя"
M = len(ALPHABET)
MOD = M * M
LANG_BIGRAMS = ("ст", "но", "то", "на", "ен")


def egcd(a, b):
  if b == 0:
    return a, 1, 0
  g, x1, y1 = egcd(b, a % b)
  return g, y1, x1 - (a // b) * y1


def modinv(a, m):
  g, x, _ = egcd(a, m)
  return (x % m) if g == 1 else None


def solve(a, b, m):
  a %= m
  b %= m
  d = gcd(a, m)
  if b % d != 0:
    return []
  rm = m // d
  inv = modinv(a // d, rm)
  if inv is None:
    return []
  x0 = ((b // d) * inv) % rm
  return [(x0 + i * rm) % m for i in range(d)]


def to_int(bg):
  return ALPHABET.index(bg[0]) * M + ALPHABET.index(bg[1])


def to_bg(val):
  return ALPHABET[val // M] + ALPHABET[val % M]


def decrypt(text, a, b):
  ainv = modinv(a, MOD)
  if not ainv:
    return ""
  res = []
  for i in range(0, len(text) - 1, 2):
    y = to_int(text[i : i + 2])
    res.append(to_bg((ainv * (y - b)) % MOD))
  return "".join(res)


def score(text):
  if not text or any(f in text for f in ["ыы", "ьь", "аь", "оь", "еь", "иь"]):
    return -1
  vowels = sum(text.count(v) for v in "оаеи")
  ratio = vowels / len(text)
  if not (0.2 <= ratio <= 0.5):
    return 0
  return ratio * 100 + sum(text.count(bg) * 5 for bg in LANG_BIGRAMS)


def run():
  file_path = Path(r"c:\Users\Tuf\Desktop\3 Курс\Крипта\lab3\09.txt")
  raw = file_path.read_text(encoding="utf-8-sig").lower()
  cipher = "".join(
      c for c in raw.replace("ё", "е").replace("ъ", "ь") if c in ALPHABET
  )

  bigrams = [cipher[i : i + 2] for i in range(0, len(cipher) - 1, 2)]
  counts = Counter(bigrams)
  total_bg = len(bigrams)

  top5_lines = ["Топ-5 біграм шифртексту:"]
  for bg, cnt in counts.most_common(5):
    top5_lines.append(f"  {bg}: {cnt} ({cnt / total_bg:.4f})")
  top5_block = "\n".join(top5_lines)
  print(top5_block)

  c_top = [bg for bg, _ in counts.most_common(6)]

  keys = set()
  for p1 in LANG_BIGRAMS:
    for p2 in LANG_BIGRAMS:
      if p1 == p2:
        continue
      x1, x2 = to_int(p1), to_int(p2)
      for c1 in c_top:
        for c2 in c_top:
          if c1 == c2:
            continue
          y1, y2 = to_int(c1), to_int(c2)
          for a in solve(x1 - x2, y1 - y2, MOD):
            if gcd(a, MOD) == 1:
              keys.add((a, (y1 - a * x1) % MOD))

  best = max(
      (
          (score(decrypt(cipher, a, b)), a, b, decrypt(cipher, a, b))
          for a, b in keys
      ),
      key=lambda x: x[0],
      default=(0, 0, 0, ""),
  )

  if best[0] > 0:
    print(f"[+] Знайдено ключ: a = {best[1]}, b = {best[2]}")
    print(f"[+] Текст:\n{best[3][:300]}...")
    Path(r"c:\Users\Tuf\Desktop\3 Курс\Крипта\lab3\decrypted_09.txt").write_text(
        best[3], encoding="utf-8"
    )
    Path(r"c:\Users\Tuf\Desktop\3 Курс\Крипта\lab3\results.txt").write_text(
        f"{top5_block}\n\nКлюч: a={best[1]}, b={best[2]}\n\n{best[3]}",
        encoding="utf-8",
    )
  else:
    print("[-] Ключ не знайдено.")


if __name__ == "__main__":
  run()