"""Комп'ютерний практикум №2. Криптоаналіз шифру Віженера.
Алфавіт: 32 малі російські літери без «ё» (m = 32).
"""
import re
from collections import Counter

ALPHABET = "абвгдежзийклмнопрстуфхцчшщъыьэюя"
M = len(ALPHABET)
IDX = {c: i for i, c in enumerate(ALPHABET)}

# Кількість літер з КП1 («Война и мир», текст без пробілів, 1 485 071 літера;
# «ё» (10 входжень) додано до «е»).
RU_COUNTS = {
    'о': 169910,
    'е': 122400,
    'а': 122235,
    'и': 98446,
    'н': 97600,
    'т': 86266,
    'с': 78093,
    'л': 75331,
    'в': 67304,
    'р': 66048,
    'к': 51372,
    'д': 45146,
    'м': 44384,
    'у': 41308,
    'п': 38548,
    'я': 33325,
    'ь': 29491,
    'г': 29259,
    'ы': 28716,
    'б': 26424,
    'з': 25244,
    'ч': 21633,
    'й': 17204,
    'ж': 15474,
    'ш': 13737,
    'х': 12853,
    'ю': 9469,
    'ц': 5299,
    'э': 4745,
    'щ': 4229,
    'ф': 2922,
    'ъ': 656,
}
_s = sum(RU_COUNTS.values())
RU_FREQ = {c: n / _s for c, n in RU_COUNTS.items()}
I_THEOR = sum(p * p for p in RU_FREQ.values())   # теоретичний індекс мови
I_RANDOM = 1 / M                                  # рівноімовірний алфавіт


def clean(text: str) -> str:
    """Приведення тексту до алфавіту: нижній регістр, ё→е, лише 32 літери."""
    text = text.lower().replace("ё", "е")
    return re.sub(f"[^{ALPHABET}]", "", text)


def encrypt(text: str, key: str) -> str:
    k = [IDX[c] for c in key]
    return "".join(ALPHABET[(IDX[c] + k[i % len(k)]) % M] for i, c in enumerate(text))


def decrypt(text: str, key: str) -> str:
    k = [IDX[c] for c in key]
    return "".join(ALPHABET[(IDX[c] - k[i % len(k)]) % M] for i, c in enumerate(text))


def index_of_coincidence(text: str) -> float:
    n = len(text)
    if n < 2:
        return 0.0
    return sum(v * (v - 1) for v in Counter(text).values()) / (n * (n - 1))


def blocks(text: str, r: int):
    return [text[i::r] for i in range(r)]


def mean_block_ic(text: str, r: int) -> float:
    b = blocks(text, r)
    return sum(index_of_coincidence(x) for x in b) / r


def d_stat(text: str, r: int) -> int:
    """D_r — кількість однакових літер на відстані r."""
    return sum(1 for i in range(len(text) - r) if text[i] == text[i + r])


def caesar_shift_by_max(block: str, x_star: str = "о") -> int:
    """k = (y* − x*) mod m, y* — найчастіша літера блоку."""
    y_star = Counter(block).most_common(1)[0][0]
    return (IDX[y_star] - IDX[x_star]) % M


def chi_score(block: str, k: int) -> float:
    """M_i(g) = Σ p_t · N_{t+g}(Y_i): скалярний добуток частот мови і блоку,
    зсунутого на g. Максимум відповідає найімовірнішому символу ключа."""
    cnt = Counter(block)
    return sum(RU_FREQ[ALPHABET[t]] * cnt[ALPHABET[(t + k) % M]] for t in range(M))


def recover_key(text: str, r: int) -> str:
    return "".join(
        ALPHABET[max(range(M), key=lambda k: chi_score(b, k))] for b in blocks(text, r)
    )
