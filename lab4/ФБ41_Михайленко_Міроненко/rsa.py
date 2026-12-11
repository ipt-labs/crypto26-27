"""Навчальна схема RSA над цілими числами (без доповнення)."""

from prime import check_prime, gcd, inverse, mod_power


def GenerateKeyPair(p, q):
    if p == q or min(p, q) <= 2 or not (check_prime(p)[0] and check_prime(q)[0]):
        raise ValueError("Для RSA потрібні два різні непарні прості числа.")
    phi = (p - 1) * (q - 1)
    e = 65537
    if e >= phi or gcd(e, phi) != 1:
        e = 3
        while gcd(e, phi) != 1:
            e += 2
    d = inverse(e, phi)
    return (p * q, e), (d, p, q)


def _apply_exponent(value, exponent, modulus):
    if not 0 <= value < modulus:
        raise ValueError("Представник має належати інтервалу [0, n).")
    return mod_power(value, exponent, modulus)


def Encrypt(message, public_key):
    n, e = public_key
    return _apply_exponent(message, e, n)


def Decrypt(ciphertext, private_key):
    d, p, q = private_key
    return _apply_exponent(ciphertext, d, p * q)


def Sign(message, private_key):
    d, p, q = private_key
    return _apply_exponent(message, d, p * q)


def Verify(message, signature, public_key):
    n, e = public_key
    if not (0 <= message < n and 0 <= signature < n):
        return False
    return mod_power(signature, e, n) == message


def SendKey(key, sender_private, recipient_public):
    _, p, q = sender_private
    sender_n = p * q
    recipient_n, _ = recipient_public
    if sender_n > recipient_n or not 0 < key < sender_n:
        raise ValueError("Потрібно 0 < k < n_A ≤ n_B.")
    signature = Sign(key, sender_private)
    return Encrypt(key, recipient_public), Encrypt(signature, recipient_public)


def ReceiveKey(encrypted_key, encrypted_signature, recipient_private, sender_public):
    _, p, q = recipient_private
    sender_n, _ = sender_public
    if sender_n > p * q:
        raise ValueError("Для цього напрямку передачі потрібно n_A ≤ n_B.")
    key = Decrypt(encrypted_key, recipient_private)
    signature = Decrypt(encrypted_signature, recipient_private)
    if key == 0 or not Verify(key, signature, sender_public):
        raise ValueError("Відхилено ключ або підпис відправника.")
    return key
