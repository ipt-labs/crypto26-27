"""КП №2: шифр Віженера, частотний криптоаналіз, варіант 18."""
import csv
import math
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
A = 'абвгдежзийклмнопрстуфхцчшщъыьэюя'
M = len(A)
INDEX = {c: i for i, c in enumerate(A)}


def normalize(text):
    return ''.join(c for c in text.lower().replace('ё', 'е') if c in INDEX)


def transform(text, key, direction=1):
    return ''.join(A[(INDEX[c] + direction * INDEX[key[i % len(key)]]) % M]
                   for i, c in enumerate(text))


def ic(text):
    n = len(text)
    return sum(v * (v - 1) for v in Counter(text).values()) / (n * (n - 1)) if n > 1 else 0.0


def mean_ic(text, r):
    return sum(ic(text[j::r]) for j in range(r)) / r


def coincidences(text, r):
    return sum(a == b for a, b in zip(text, text[r:]))


def load_frequencies():
    counts = Counter()
    with (ROOT / 'language_frequencies.csv').open(encoding='utf-8-sig', newline='') as f:
        for row in csv.DictReader(f):
            c = normalize(row['Symbol'])
            if len(c) == 1:
                counts[c] += int(row['Count'])
    total = sum(counts.values())
    if not total:
        raise ValueError('Empty frequency table')
    return {c: counts[c] / total for c in A}


def write_csv(name, header, rows):
    with (ROOT / name).open('w', encoding='utf-8', newline='') as f:
        w = csv.writer(f)
        w.writerow(header)
        w.writerows(rows)


def recover(text, r, freq):
    key, mode_key, details = [], [], []
    common = max(A, key=freq.get)
    for j in range(r):
        block = text[j::r]
        counts = Counter(block)
        top = counts.most_common(1)[0][0]
        mode = A[(INDEX[top] - INDEX[common]) % M]
        mode_key.append(mode)
        # Maximum log-likelihood over all 32 Caesar shifts.
        scores = [(sum(n * math.log(max(freq[A[(INDEX[c] - k) % M]], 1e-12))
                       for c, n in counts.items()), k) for k in range(M)]
        scores.sort(reverse=True)
        best_score, best = scores[0]
        key.append(A[best])
        details.append((j + 1, len(block), top, counts[top], mode, A[best],
                        A[scores[1][1]], best_score - scores[1][0],
                        ' '.join(f'{c}:{n}' for c, n in counts.most_common(5))))
    return ''.join(key), ''.join(mode_key), details


def main():
    plain = normalize((ROOT / 'plaintext.txt').read_text(encoding='utf-8'))
    cipher = normalize((ROOT / 'variant18.txt').read_text(encoding='utf-8'))
    assert len(plain) == 1350, f'Unexpected plaintext length: {len(plain)}'
    assert len(cipher) == 8443, f'Unexpected variant length: {len(cipher)}'
    freq = load_frequencies()
    theory = sum(p*p for p in freq.values())
    lines = [f'Plaintext length: {len(plain)} letters, {len(plain.encode("utf-8"))} bytes',
             f'Variant 18 length: {len(cipher)} letters',
             f'Theoretical IC from lab 1: {theory:.8f}', f'Uniform IC: {1/M:.8f}',
             f'Plaintext IC: {ic(plain):.8f}', '', 'Encryption experiments:']
    rows = [(0, '', len(plain), f'{ic(plain):.8f}')]
    for key in ('да', 'мир', 'ключ', 'слово', 'криптография'):
        y = transform(plain, key)
        assert transform(y, key, -1) == plain
        (ROOT / f'encrypted_r{len(key)}.txt').write_text(y + '\n', encoding='utf-8')
        rows.append((len(key), key, len(y), f'{ic(y):.8f}'))
        lines.append(f'r={len(key):2d}, key={key}, IC={ic(y):.8f}')
    write_csv('encryption_ic.csv', ['r', 'key', 'length', 'IC'], rows)
    lines += ['', f'Variant ciphertext IC: {ic(cipher):.8f}', 'Period scan:']
    stats = []
    for r in range(1, 31):
        avg, d = mean_ic(cipher, r), coincidences(cipher, r)
        stats.append((r, avg, d, d / (len(cipher)-r)))
        lines.append(f'r={r:2d} mean_IC={avg:.8f} D={d:4d} rate={d/(len(cipher)-r):.8f}')
    write_csv('period_analysis.csv', ['r', 'mean_IC', 'D', 'D_rate'], stats)
    # Choose smallest strong peak to avoid taking a multiple of the true period.
    peak = max(x[1] for x in stats)
    threshold = 1/M + 0.90*(peak - 1/M)
    r = min(x[0] for x in stats if x[1] >= threshold)
    key, mode_key, details = recover(cipher, r, freq)
    write_csv('key_recovery.csv', ['position', 'block_size', 'most_common_cipher', 'count',
              'mode_key_letter', 'likelihood_key_letter', 'runner_up', 'log_score_margin', 'top5'], details)
    decoded = transform(cipher, key, -1)
    assert transform(decoded, key) == cipher
    (ROOT / 'decrypted.txt').write_text(decoded + '\n', encoding='utf-8')
    lines += ['', f'Selected period: {r} (threshold {threshold:.8f})',
              f'Most-frequent-letter key: {mode_key}', f'Likelihood key: {key}',
              f'Decrypted preview: {decoded[:250]}', 'Re-encryption matches ciphertext (implementation check).',
              '', 'Alternative periods:']
    alternatives = sorted({x for x in (5, 10, 20, 30, r-1, r+1) if 1 <= x <= 30 and x != r})
    alt_rows = []
    for alt in alternatives:
        ak, _, _ = recover(cipher, alt, freq)
        ap = transform(cipher, ak, -1)
        _, avg, d, rate = stats[alt-1]
        alt_rows.append((alt, avg, d, rate, ak, ap[:160]))
        lines.append(f'r={alt}, key={ak}, preview={ap[:100]}')
    write_csv('alternative_periods.csv', ['r', 'mean_IC', 'D', 'D_rate', 'key', 'preview'], alt_rows)
    # Prediction is calculated before performing the experiment.
    pos = 0
    predicted = len(range(pos, len(cipher), r))
    wrong_key = A[(INDEX[key[pos]] + 1) % M] + key[1:]
    lines += ['', f'Prediction: changing key position 1 will alter {predicted} letters, every {r} positions.']
    wrong = transform(cipher, wrong_key, -1)
    differences = [i for i, (a, b) in enumerate(zip(decoded, wrong)) if a != b]
    assert differences == list(range(pos, len(cipher), r))
    (ROOT / 'decrypted_wrong_key.txt').write_text(wrong + '\n', encoding='utf-8')
    lines += [f'Wrong key: {wrong_key}', f'Actual changed letters: {len(differences)} / {len(cipher)} ({100*len(differences)/len(cipher):.4f}%)',
              f'First changed positions (1-based): {[i+1 for i in differences[:10]]}',
              f'Wrong-key preview: {wrong[:250]}']
    result = '\n'.join(lines) + '\n'
    (ROOT / 'results.txt').write_text(result, encoding='utf-8')
    print(result)


if __name__ == '__main__':
    main()
