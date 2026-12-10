import random
from lab43 import load_keys_from_json
from lab44 import Encrypt, Decrypt, Sign, Verify, _extract_d_and_n, to_hex


def SendKey(
    k: int,
    sender_private_key: tuple[int, int] | tuple[int, int, int],
    recipient_public_key: tuple[int, int],
) -> tuple[int, int]:
    """
    Протокол роботи відправника A у схемі конфіденційного розсилання ключів.
    Приймає:
      k                    - секретне значення (0 < k < n)
      sender_private_key   - секретний ключ відправника (d, n) або (d, p, q)
      recipient_public_key - відкритий ключ отримувача (n1, e1)
    Повертає пару (k1, S1), що передається по відкритому каналу.
    """
    _, n = _extract_d_and_n(sender_private_key)
    n1, _ = recipient_public_key

    if n1 < n:
        raise ValueError(
            "Порушено обов'язкову умову протоколу n1 >= n. "
            "Відправник повинен згенерувати пару ключів із меншим модулем."
        )
    if not (0 < k < n):
        raise ValueError("Секретне значення k повинно задовольняти умову 0 < k < n.")

    # 1. Підтвердження справжності: підписуємо k на секретному ключі відправника A
    _, S = Sign(k, sender_private_key)

    # 2. Конфіденційність: шифруємо k та підпис S на відкритому ключі отримувача B
    k1 = Encrypt(k, recipient_public_key)
    S1 = Encrypt(S, recipient_public_key)

    return k1, S1


def ReceiveKey(
    received_message: tuple[int, int],
    recipient_private_key: tuple[int, int] | tuple[int, int, int],
    sender_public_key: tuple[int, int],
) -> tuple[int, bool]:
    """
    Протокол роботи отримувача B у схемі конфіденційного розсилання ключів.
    Приймає:
      received_message      - отримана пара (k1, S1)
      recipient_private_key - секретний ключ отримувача (d1, n1) або (d1, p1, q1)
      sender_public_key     - відкритий ключ відправника (n, e)
    Повертає кортеж (k, is_authentic), де is_authentic - результат автентифікації.
    """
    k1, S1 = received_message
    _, n1 = _extract_d_and_n(recipient_private_key)
    n, _ = sender_public_key

    if n1 < n:
        return 0, False

    # 1. Конфіденційність: розшифровуємо k1 та S1 секретним ключем отримувача B
    k = Decrypt(k1, recipient_private_key)
    S = Decrypt(S1, recipient_private_key)

    # 2. Перевірка коректності діапазону отриманого ключа k
    if not (0 < k < n):
        return k, False

    # 3. Автентифікація: перевіряємо підпис S відкритим ключем відправника A
    is_authentic = Verify((k, S), sender_public_key)
    return k, is_authentic


if __name__ == "__main__":
    keys = load_keys_from_json("rsa_keys.json")
    pub_a, priv_a = keys["A"]
    pub_b, priv_b = keys["B"]

    n, e = pub_a
    n1, e1 = pub_b

    # Випадково обираємо секретний ключ k з інтервалу 0 < k < n
    k = random.randint(1, n - 1)

    print("=== Протокол конфіденційного розсилання ключів (A -> B) ===")
    print(f"n  (модуль A, {n.bit_length()} біт)  = {to_hex(n)}")
    print(f"n1 (модуль B, {n1.bit_length()} біт) = {to_hex(n1)}")
    print(f"Умова n1 >= n виконується: {n1 >= n}")

    # Крок відправника A
    _, S_sender = Sign(k, priv_a)  # проміжний підпис для наочності у звіті
    k1, S1 = SendKey(k, priv_a, pub_b)

    print("\n--- 1. Дії абонента A ---")
    print(f"Згенерований секрет k (hex)             = {to_hex(k)}")
    print(f"Підпис S = k^d mod n (hex)              = {to_hex(S_sender)}")
    print(f"Зашифрований ключ k1 = k^e1 mod n1      = {to_hex(k1)}")
    print(f"Зашифрований підпис S1 = S^e1 mod n1    = {to_hex(S1)}")
    print("Повідомлення (k1, S1) передано відкритим каналом абоненту B.")

    # Крок отримувача B
    k_received, is_authentic = ReceiveKey((k1, S1), priv_b, pub_a)
    S_received = Decrypt(S1, priv_b)  # проміжний відновлений підпис для наочності у звіті

    print("\n--- 2. Дії абонента B ---")
    print(f"Розшифрований ключ k = k1^d1 mod n1     = {to_hex(k_received)}")
    print(f"Розшифрований підпис S = S1^d1 mod n1   = {to_hex(S_received)}")
    print(f"Перевірка підпису k == S^e mod n        : {is_authentic}")
    print(f"Отриманий ключ збігається з початковим  : {k_received == k}")

    # Негативний тест: імітація підміни даних у каналі
    _, fake_valid = ReceiveKey((k1 ^ 1, S1), priv_b, pub_a)
    print(f"Перевірка при спотворенні k1 в каналі   : {fake_valid}")