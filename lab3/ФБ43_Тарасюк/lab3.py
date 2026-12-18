"""Lab 3: affine bigram cipher, variant 18. Python standard library only."""
from pathlib import Path
from collections import Counter
from itertools import combinations, permutations
from math import log2
import csv

ALPHABET = 'абвгдежзийклмнопрстуфхцчшщьыэюя'
M = len(ALPHABET)
N = M * M
INDEX = {c: i for i, c in enumerate(ALPHABET)}
BIGRAMS = [a+b for a in ALPHABET for b in ALPHABET]
COMMON = ['ст', 'но', 'то', 'на', 'ен']
BASE = Path(__file__).resolve().parent


def normalize(text):
    return ''.join(c for c in text.lower().replace('ё', 'е').replace('ъ', 'ь') if c in INDEX)


def egcd(a, b):
    """Return gcd and Bezout coefficients for nonnegative integers."""
    r0, r1, u0, u1, v0, v1 = a, b, 1, 0, 0, 1
    while r1:
        q = r0 // r1
        r0, r1 = r1, r0 - q*r1
        u0, u1 = u1, u0 - q*u1
        v0, v1 = v1, v0 - q*v1
    return r0, u0, v0


def inverse(a, n=N):
    d, u, _ = egcd(a % n, n)
    if d != 1:
        raise ValueError('No modular inverse')
    return u % n


def solve_congruence(a, b, n=N):
    """All solutions of a*x = b (mod n), including noninvertible a."""
    a, b = a % n, b % n
    d, _, _ = egcd(a, n)
    if b % d:
        return []
    n1 = n // d
    x0 = (inverse(a//d, n1)*(b//d)) % n1 if n1 > 1 else 0
    return [x0 + i*n1 for i in range(d)]


def number(bg):
    return INDEX[bg[0]]*M + INDEX[bg[1]]


def bigram_counts(text, offset=0, step=2):
    return Counter(text[i:i+2] for i in range(offset, len(text)-1, step))


def encode_pairs(text):
    if len(text) % 2:
        raise ValueError('Ciphertext length must be even')
    return [number(text[i:i+2]) for i in range(0, len(text), 2)]


def decrypt(values, a, b):
    inv = inverse(a)
    table = [BIGRAMS[(inv*(y-b)) % N] for y in range(N)]
    return ''.join(table[y] for y in values)


def encrypt(text, a, b):
    inverse(a)  # validate the key
    return ''.join(BIGRAMS[(a*x+b) % N] for x in encode_pairs(text))


def candidates(plain_top, cipher_top):
    found = {}
    counts = Counter()
    for x1, x2 in combinations(plain_top, 2):
        for y1, y2 in permutations(cipher_top, 2):
            counts['mappings'] += 1
            X1, X2, Y1, Y2 = map(number, (x1, x2, y1, y2))
            solutions = solve_congruence(X1-X2, Y1-Y2)
            counts['no_solution' if not solutions else 'multiple' if len(solutions)>1 else 'single'] += 1
            counts['raw_solutions'] += len(solutions)
            for a in solutions:
                if egcd(a, N)[0] != 1:
                    counts['noninvertible'] += 1
                    continue
                b = (Y1-a*X1) % N
                counts['valid_occurrences'] += 1
                found.setdefault((a,b), []).append((x1,y1,x2,y2,len(solutions)))
    return found, counts


def model(counts, alphabet):
    # Add-one smoothing prevents undefined log-probabilities.
    total = sum(counts.values()) + len(alphabet)
    return {g: -log2((counts[g]+1)/total) for g in alphabet}


def score(text, mono_model, cross_model):
    mono = Counter(text)
    cross = bigram_counts(text, offset=1)
    s1 = sum(n*mono_model[g] for g,n in mono.items()) / len(text)
    s2 = sum(n*cross_model[g] for g,n in cross.items()) / sum(cross.values())
    # Lower cross-entropy is better. Crossing pairs carry language evidence
    # not preserved as independent encrypted pairs.
    return s1+s2, s1, s2


def write_csv(name, header, rows):
    with (BASE/name).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def self_test():
    assert egcd(31, 961)[0] == 31
    assert inverse(5)*5 % N == 1
    assert solve_congruence(31, 1) == []
    assert len(solve_congruence(31, 62)) == 31
    for a,b in [(0,0), (0,1), (31,62), (5,9), (-31,62), (62,93)]:
        assert solve_congruence(a,b) == [x for x in range(N) if (a*x-b)%N == 0]
    t = 'стнотонаен'
    assert decrypt(encode_pairs(encrypt(t, 5, 123)), 5, 123) == t


def main():
    self_test()
    ref = normalize((BASE/'reference.txt').read_text(encoding='utf-8-sig'))
    raw = (BASE/'variant18.txt').read_text(encoding='utf-8-sig')
    # Ignore formatting whitespace only; do not silently drop cipher letters.
    cipher = ''.join(raw.split())
    if not cipher or any(c not in INDEX for c in cipher):
        raise ValueError('Unexpected ciphertext alphabet')
    values = encode_pairs(cipher)
    rc, cc = bigram_counts(ref), bigram_counts(cipher)
    ref_top = [g for g,_ in rc.most_common(5)]
    cipher_top = [g for g,_ in cc.most_common(5)]
    mono_model = model(Counter(ref), ALPHABET)
    cross_model = model(bigram_counts(ref, offset=1), BIGRAMS)
    keys, counts = candidates(COMMON, cipher_top)
    if not keys:
        raise ValueError('No candidate keys')
    ranking = []
    for (a,b), evidence in keys.items():
        text = decrypt(values, a, b)
        total, s1, s2 = score(text, mono_model, cross_model)
        ranking.append((total, a, b, s1, s2, len(evidence), text))
    ranking.sort()
    best, a, b, s1, s2, support, text = ranking[0]
    assert encrypt(text, a, b) == cipher
    (BASE/'decrypted.txt').write_text(text+'\n', encoding='utf-8')
    write_csv('bigram_frequencies.csv', ['source','rank','bigram','count','frequency'],
              [(source, i, g, k, f'{k/sum(c.values()):.9f}') for source,c in [('reference',rc),('ciphertext',cc)] for i,(g,k) in enumerate(c.most_common(5),1)])
    write_csv('candidate_keys.csv', ['rank','a','b','score','mono_cross_entropy','boundary_cross_entropy','support','preview'],
              [(i, aa, bb, f'{sc:.9f}', f'{s_1:.9f}', f'{s_2:.9f}', su, t[:120]) for i,(sc,aa,bb,s_1,s_2,su,t) in enumerate(ranking,1)])
    write_csv('key_mappings.csv', ['plain_1','cipher_1','plain_2','cipher_2','equation_solutions'], keys[(a,b)])
    lines = ['Lab 3 / variant 18', f'Alphabet ({M}): {ALPHABET}', f'Modulus: {N}', 'Arithmetic self-tests: passed',
             f'Reference letters: {len(ref)}', f'Ciphertext letters: {len(cipher)}, bigrams: {len(values)}',
             f'Methodical top 5: {", ".join(COMMON)}', f'Reference top 5: {rc.most_common(5)}', f'Ciphertext top 5: {cc.most_common(5)}',
             'Candidate generation using methodical top 5:']
    for label in ['mappings','no_solution','single','multiple','raw_solutions','noninvertible','valid_occurrences']:
        lines.append(f'{label}: {counts[label]}')
    lines += [f'Unique candidate keys: {len(keys)}', 'Score = mono cross-entropy + crossing-bigram cross-entropy; lower is better.',
              f'Reference score: {score(ref, mono_model, cross_model)}', 'Top 10 candidates:']
    for i,(sc,aa,bb,s_1,s_2,su,t) in enumerate(ranking[:10],1):
        lines.append(f'{i}. a={aa}, b={bb}, score={sc:.9f}, mono={s_1:.9f}, crossing={s_2:.9f}, mappings={su}, preview={t[:100]}')
    lines += [f'Selected key: a={a}, b={b}', f'Inverse a: {inverse(a)}', f'Winning mappings: {keys[(a,b)]}',
              'Re-encryption matches ciphertext: True', f'Decrypted preview: {text[:500]}']
    report = '\n'.join(lines)+'\n'
    (BASE/'results.txt').write_text(report, encoding='utf-8')
    print(report)


if __name__ == '__main__':
    main()
