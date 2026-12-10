import random
from lab41 import mod_pow
from lab43 import load_keys_from_json


def _extract_d_and_n(private_key: tuple[int, int] | tuple[int, int, int]) -> tuple[int, int]:
    """
    Витягує лише необхідні для операцій Decrypt/Sign параметри (d, n)
    із переданого секретного ключа формату (d, n) або (d, p, q).
    """
    if len(private_key) == 2:
        d, n = private_key
    elif len(private_key) == 3:
        d, p, q = private_key
        n = p * q
    else:
        raise ValueError("Секретний ключ повинен мати формат (d, n) або (d, p, q).")
    return d, n


def Encrypt(message: int, public_key: tuple[int, int]) -> int:
    """
    Шифрування повідомлення M для адресата за його відкритим ключем (n, e):
    C = M^e mod n.
    """
    n, e = public_key
    if not (0 <= message < n):
        raise ValueError("Повідомлення M повинно задовольняти умову 0 <= M < n.")
    return mod_pow(message, e, n)


def Decrypt(
    ciphertext: int,
    private_key: tuple[int, int] | tuple[int, int, int],
) -> int:
    """
    Розшифрування криптограми C за допомогою секретного ключа (d, n) або (d, p, q):
    M = C^d mod n.
    """
    d, n = _extract_d_and_n(private_key)
    if not (0 <= ciphertext < n):
        raise ValueError("Криптограма C повинна задовольняти умову 0 <= C < n.")
    return mod_pow(ciphertext, d, n)


def Sign(
    message: int,
    private_key: tuple[int, int] | tuple[int, int, int],
) -> tuple[int, int]:
    """
    Створення цифрового підпису S = M^d mod n для повідомлення M.
    Повертає підписане повідомлення (M, S).
    """
    d, n = _extract_d_and_n(private_key)
    if not (0 <= message < n):
        raise ValueError("Повідомлення M повинно задовольняти умову 0 <= M < n.")
    signature = mod_pow(message, d, n)
    return message, signature


def Verify(
    signed_message: tuple[int, int],
    public_key: tuple[int, int],
) -> bool:
    """
    Перевірка підписаного повідомлення (M, S) за відкритим ключем (n, e):
    перевіряє виконання рівності M == S^e mod n.
    """
    message, signature = signed_message
    n, e = public_key
    if not (0 <= message < n and 0 <= signature < n):
        return False
    return message == mod_pow(signature, e, n)


def to_hex(value: int) -> str:
    """Повертає шістнадцяткове подання у верхньому регістрі."""
    return format(value, "X")


if __name__ == "__main__":
    keys = load_keys_from_json("rsa_keys.json")
    pub_a, priv_a = keys["A"]
    pub_b, priv_b = keys["B"]

    n_a, e_a = pub_a
    n_b, e_b = pub_b

    # Оскільки n_a <= n_b, випадкове повідомлення M з [1, n_a - 1] коректне для обох абонентів
    M = random.randint(1, n_a - 1)
    print(f"Випадкове відкрите повідомлення M ({M.bit_length()} біт):")
    print(f"  M (hex) = {to_hex(M)}")

    # --- Тестування для абонента A ---
    C_a = Encrypt(M, pub_a)
    M_dec_a = Decrypt(C_a, priv_a)
    signed_a = Sign(M, priv_a)
    is_valid_a = Verify(signed_a, pub_a)
    is_tampered_a = Verify((M ^ 1, signed_a[1]), pub_a)  # перевірка реакції на спотворення

    print("\n=== Операції RSA для абонента A ===")
    print(f"Криптограма C_A (hex)         = {to_hex(C_a)}")
    print(f"Розшифроване M_dec_A == M     : {M_dec_a == M}")
    print(f"Цифровий підпис S_A (hex)     = {to_hex(signed_a[1])}")
    print(f"Перевірка підпису Verify      : {is_valid_a}")
    print(f"Перевірка спотвореного M^1    : {is_tampered_a}")

    # --- Тестування для абонента B ---
    C_b = Encrypt(M, pub_b)
    M_dec_b = Decrypt(C_b, priv_b)
    signed_b = Sign(M, priv_b)
    is_valid_b = Verify(signed_b, pub_b)
    is_tampered_b = Verify((M ^ 1, signed_b[1]), pub_b)

    print("\n=== Операції RSA для абонента B ===")
    print(f"Криптограма C_B (hex)         = {to_hex(C_b)}")
    print(f"Розшифроване M_dec_B == M     : {M_dec_b == M}")
    print(f"Цифровий підпис S_B (hex)     = {to_hex(signed_b[1])}")
    print(f"Перевірка підпису Verify      : {is_valid_b}")
    print(f"Перевірка спотвореного M^1    : {is_tampered_b}")