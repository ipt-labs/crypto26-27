#!/usr/bin/env python3
"""Комп'ютерний практикум №3: криптоаналіз афінної біграмної підстановки."""
import sys
import math
from collections import Counter
from itertools import permutations

# Два можливі порядки нумерації (відрізняються місцями ы та ь).
ALPHABETS = ["абвгдежзийклмнопрстуфхцчшщыьэюя",   # класичний алфавітний: ...щ ы ь э ю я
             "абвгдежзийклмнопрстуфхцчшщьыэюя"]   # ...щ ь ы э ю я
M = 31
M2 = M * M
ALPHABET = ALPHABETS[0]
IDX = {c: i for i, c in enumerate(ALPHABET)}


def set_alphabet(alph):
    global ALPHABET, IDX
    ALPHABET = alph
    IDX = {c: i for i, c in enumerate(alph)}

LANG_TOP = ["ст", "но", "то", "на", "ен"]


# ---------- модулярна арифметика ----------
def egcd(a, b):
    """Розширений алгоритм Евкліда: повертає (d, u, v), d = a*u + b*v."""
    u0, u1, v0, v1 = 1, 0, 0, 1
    r0, r1 = a, b
    while r1 != 0:
        q = r0 // r1
        r0, r1 = r1, r0 - q * r1
        u0, u1 = u1, u0 - q * u1
        v0, v1 = v1, v0 - q * v1
    return r0, u0, v0


def mod_inverse(a, n):
    d, u, _ = egcd(a % n, n)
    if d != 1:
        return None
    return u % n


def solve_linear(a, b, n):
    """Усі розв'язки a*x ≡ b (mod n)."""
    a, b = a % n, b % n
    d = math.gcd(a, n)
    if d == 1:
        return [mod_inverse(a, n) * b % n]
    if b % d != 0:
        return []
    a1, b1, n1 = a // d, b // d, n // d
    x0 = mod_inverse(a1, n1) * b1 % n1
    return [x0 + k * n1 for k in range(d)]


# ---------- біграми ----------
def clean(text):
    text = text.lower().replace("ё", "е").replace("ъ", "ь")
    return "".join(c for c in text if c in IDX)


def bigram_num(bg):
    return IDX[bg[0]] * M + IDX[bg[1]]


def num_bigram(x):
    return ALPHABET[x // M] + ALPHABET[x % M]


def top_bigrams(text, k=5):
    """Частоти біграм, що не перетинаються."""
    cnt = Counter(text[i:i + 2] for i in range(0, len(text) - 1, 2))
    total = sum(cnt.values())
    return [(bg, c, c / total) for bg, c in cnt.most_common(k)]


def decrypt(text, a, b):
    a_inv = mod_inverse(a, M2)
    out = []
    for i in range(0, len(text) - 1, 2):
        y = bigram_num(text[i:i + 2])
        out.append(num_bigram(a_inv * (y - b) % M2))
    return "".join(out)


# ---------- генерація кандидатів ----------
def candidate_keys(cipher_top):
    keys = {}
    for (x1, x2) in permutations(LANG_TOP, 2):
        for (y1, y2) in permutations(cipher_top, 2):
            X1, X2, Y1, Y2 = map(bigram_num, (x1, x2, y1, y2))
            for a in solve_linear(X1 - X2, Y1 - Y2, M2):
                if math.gcd(a, M) != 1:      # a має бути оборотним за mod m^2
                    continue
                b = (Y1 - a * X1) % M2
                keys.setdefault((a, b), (x1, y1, x2, y2))
    return keys


# ---------- розпізнавач російської мови ----------
# Еталонні частоти літер російської мови (ь+ъ, е+ё об'єднано)
RU_FREQ = {
    'о': .1097, 'е': .0849, 'а': .0801, 'и': .0735, 'н': .0670, 'т': .0626,
    'с': .0547, 'р': .0473, 'в': .0454, 'л': .0440, 'к': .0349, 'м': .0321,
    'д': .0298, 'п': .0281, 'у': .0262, 'я': .0201, 'ы': .0190, 'ь': .0178,
    'г': .0170, 'з': .0165, 'б': .0159, 'ч': .0144, 'й': .0121, 'х': .0097,
    'ж': .0094, 'ш': .0073, 'ю': .0064, 'ц': .0048, 'щ': .0036, 'э': .0032,
    'ф': .0026,
}
FORBIDDEN = ["аь", "оь", "еь", "иь", "уь", "ыь", "эь", "юь", "яь", "ьь",
             "аы", "оы", "еы", "иы", "уы", "ыы", "эы", "юы", "яы", "ьы",
             "йь", "йы", "ьй", "жы", "шы", "щы", "чы", "цщ", "щщ", "жщ"]


def index_of_coincidence(text):
    n = len(text)
    cnt = Counter(text)
    return sum(c * (c - 1) for c in cnt.values()) / (n * (n - 1))


def recognizer(text):
    """Повертає (is_russian, деталі).

    Текст визнається змістовним, якщо одночасно:
      1) сумарна частота частих літер о,а,е  >= 0.20;
      2) сумарна частота рідкісних ф,щ,э     <= 0.03;
      3) індекс відповідності близький до мовного (~0.055): >= 0.045;
      4) частка заборонених біграм (рахуються всі, у т.ч. «на перетині») < 0.5 %.
    """
    n = len(text)
    cnt = Counter(text)
    freq_oae = sum(cnt[c] for c in "оае") / n
    freq_rare = sum(cnt[c] for c in "фщэ") / n
    ic = index_of_coincidence(text)
    all_bg = [text[i:i + 2] for i in range(n - 1)]
    forb = sum(1 for bg in all_bg if bg in FORBIDDEN) / len(all_bg)
    ok = freq_oae >= 0.20 and freq_rare <= 0.03 and ic >= 0.045 and forb < 0.005
    return ok, dict(oae=freq_oae, rare=freq_rare, ic=ic, forbidden=forb)


def chi2_score(text):
    n = len(text)
    cnt = Counter(text)
    return sum((cnt[c] - n * p) ** 2 / (n * p) for c, p in RU_FREQ.items())


def analyze(path, alph):
    set_alphabet(alph)
    text = clean(open(path, encoding="utf-8").read())
    print(f"=== {path}: {len(text)} символів; порядок алфавіту ...{alph[-6:]}")
    top = top_bigrams(text, 5)
    print("5 найчастіших біграм шифртексту:")
    for bg, c, f in top:
        print(f"  {bg} ({bigram_num(bg)}): {c} разів, {f:.4f}")
    keys = candidate_keys([bg for bg, _, _ in top])
    print(f"Кандидатів на ключ: {len(keys)}")
    accepted = []
    stats = []
    for (a, b), src in keys.items():
        pt = decrypt(text, a, b)
        ok, det = recognizer(pt)
        stats.append((ok, a, b, det, chi2_score(pt)))
        if ok:
            accepted.append((a, b, src, pt, det))
    rej = [s for s in stats if not s[0]]
    if rej:
        print("Відкинуті кандидати (діапазони показників):")
        for k in ("oae", "rare", "ic", "forbidden"):
            vals = [s[3][k] for s in rej]
            print(f"  {k}: {min(vals):.4f} .. {max(vals):.4f}")
    for a, b, src, pt, det in accepted:
        print(f"ПРИЙНЯТО: a={a}, b={b}; співставлення {src[0]}->{src[1]}, {src[2]}->{src[3]}")
        print("  показники:", {k: round(v, 4) for k, v in det.items()})
        print("  початок:", pt[:300])
    return text, top, keys, accepted, stats


if __name__ == "__main__":
    for p in sys.argv[1:]:
        for alph in ALPHABETS:
            text, top, keys, accepted, stats = analyze(p, alph)
            print()
            if accepted:
                a, b, _, pt, _ = accepted[0]
                out = p.rsplit(".", 1)[0] + "_decrypted.txt"
                open(out, "w", encoding="utf-8").write(pt + "\n")
                print(f"Ключ (a, b) = ({a}, {b}); відкритий текст збережено у {out}\n")
                break
