import collections
import math

# Алфавіт з 31 літери (російський без 'ё' та 'ъ')
ALPHABET = "абвгдежзийклмнопрстуфхцчшщьыэюя"
M = len(ALPHABET)      # 31
M2 = M * M             # 961
CHAR_TO_IDX = {c: i for i, c in enumerate(ALPHABET)}
IDX_TO_CHAR = {i: c for i, c in enumerate(ALPHABET)}


def egcd(a, b):
    """Розширений алгоритм Евкліда: повертає (gcd, x, y), де a*x + b*y = gcd."""
    if a == 0:
        return b, 0, 1
    g, y, x = egcd(b % a, a)
    return g, x - (b // a) * y, y


def modinv(a, n):
    """Обернений елемент до a за модулем n."""
    g, x, _ = egcd(a % n, n)
    if g != 1:
        return None
    return x % n


def solve_linear_congruence(a, b, n):
    """Розв'язання лінійного порівняння a*x ≡ b (mod n). Повертає список усіх розв'язків."""
    a %= n
    b %= n
    g, _, _ = egcd(a, n)
    if b % g != 0:
        return []
    a1, b1, n1 = a // g, b // g, n // g
    inv = modinv(a1, n1)
    x0 = (b1 * inv) % n1
    return [(x0 + i * n1) % n for i in range(g)]


def bigram_to_num(bg):
    return CHAR_TO_IDX[bg[0]] * M + CHAR_TO_IDX[bg[1]]


def num_to_bigram(num):
    return IDX_TO_CHAR[num // M] + IDX_TO_CHAR[num % M]


def clean_text(text):
    text = text.lower().replace('ё', 'е').replace('ъ', 'ь')
    return ''.join(c for c in text if c in CHAR_TO_IDX)


def decrypt(ct, a, b):
    inv_a = modinv(a, M2)
    if inv_a is None:
        return None
    res = []
    for i in range(0, len(ct) - 1, 2):
        y = bigram_to_num(ct[i:i+2])
        x = (inv_a * (y - b)) % M2
        res.append(num_to_bigram(x))
    return ''.join(res)


def score_russian(text):
    """
    Автоматичний розпізнавач російської мови:
    - заохочує високі частоти літер 'о', 'а', 'е'
    - штрафує високі частоти рідкісних літер 'ф', 'щ'
    - штрафує наявність заборонених біграм ('аь', 'ыы', 'йы', тощо)
    """
    n = len(text)
    if n == 0:
        return -1e9
    cnt = collections.Counter(text)
    freq_common = (cnt['о'] + cnt['а'] + cnt['е']) / n
    freq_rare = (cnt['ф'] + cnt['щ']) / n

    forbidden = [
        'аь', 'оь', 'уь', 'ыь', 'эь', 'юь', 'яь', 'иь', 'йь', 'ьь',
        'ыы', 'аы', 'оы', 'уы', 'еы', 'иы', 'эы', 'юы', 'яы', 'йы',
        'щй', 'шй', 'чй', 'жй', 'цй', 'хй', 'кй', 'гй', 'фй', 'пй'
    ]
    forb_rate = sum(text.count(bg) for bg in forbidden) / n

    return freq_common * 10 - freq_rare * 20 - forb_rate * 50


def crack_affine_bigram(filename, top_k=5):
    with open(filename, 'r', encoding='utf-8') as f:
        ct = clean_text(f.read())
    if len(ct) % 2 == 1:
        ct = ct[:-1]

    bigrams = [ct[i:i+2] for i in range(0, len(ct), 2)]
    top_ct = collections.Counter(bigrams).most_common(top_k)
    top_ct_bgs = [bg for bg, _ in top_ct]
    top_ru_bgs = ['ст', 'но', 'то', 'на', 'ен']

    print(f"\n=== Аналіз файлу: {filename} ===")
    print(f"Довжина (парних символів): {len(ct)}")
    print(f"Топ-{top_k} біграм шифртексту: {top_ct}")

    candidates = []
    seen = set()

    for i in range(len(top_ru_bgs)):
        for j in range(len(top_ru_bgs)):
            if i == j:
                continue
            x1 = bigram_to_num(top_ru_bgs[i])
            x2 = bigram_to_num(top_ru_bgs[j])
            dx = (x1 - x2) % M2

            for p in range(len(top_ct_bgs)):
                for q in range(len(top_ct_bgs)):
                    if p == q:
                        continue
                    y1 = bigram_to_num(top_ct_bgs[p])
                    y2 = bigram_to_num(top_ct_bgs[q])
                    dy = (y1 - y2) % M2

                    for a in solve_linear_congruence(dx, dy, M2):
                        if a == 0 or math.gcd(a, M2) != 1:
                            continue
                        b = (y1 - a * x1) % M2
                        if (a, b) in seen:
                            continue
                        seen.add((a, b))
                        pt = decrypt(ct, a, b)
                        if pt:
                            sc = score_russian(pt)
                            candidates.append((sc, a, b, pt, f"{top_ru_bgs[i]}->{top_ct_bgs[p]}, {top_ru_bgs[j]}->{top_ct_bgs[q]}"))

    candidates.sort(key=lambda x: x[0], reverse=True)
    best_sc, best_a, best_b, best_pt, best_pair = candidates[0]

    print(f"Найкращий ключ: a = {best_a}, b = {best_b} (зіставлення: {best_pair})")
    print(f"Оцінка розпізнавача: {best_sc:.4f}")
    print(f"Початок розшифрованого тексту:\n{best_pt[:300]}...")

    out_file = f"decrypted_{filename}.txt"
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(best_pt)
    print(f"Повний розшифрований текст збережено у: {out_file}")


if __name__ == "__main__":
    crack_affine_bigram("13.txt")
    crack_affine_bigram("V13")