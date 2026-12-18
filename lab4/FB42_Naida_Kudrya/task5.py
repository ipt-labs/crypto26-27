import random
from pathlib import Path

from common import (
    Decrypt,
    Encrypt,
    ReceiveKey,
    SendKey,
    Sign,
    Verify,
    load_keys,
)


def main() -> None:
    filename = Path(__file__).resolve().with_name("keys.txt")
    public_a, private_a, public_b, private_b = load_keys(filename)
    n = public_a[0]

    random.seed(9)
    key = random.randrange(2, n)

    print("ЗАВДАННЯ 5. ПРОТОКОЛ РОЗСИЛАННЯ КЛЮЧІВ A -> B")
    print()
    print("Спільні параметри:")
    print("  n (модуль A) =", n)
    print("  n1 (модуль B) =", public_b[0])
    print("  n <= n1:", n <= public_b[0])
    print()
    print("Ключ, який A хоче передати B:")
    print("k =", key)
    print()

    print("КРОК 1. Абонент A формує підпис ключа своїм секретним ключем d:")
    signature = Sign(key, private_a)
    print("S = k^d mod n =", signature)
    print()

    print("КРОК 2. Абонент A шифрує k і S відкритим ключем B (e1, n1):")
    encrypted_key, encrypted_signature = SendKey(key, private_a, public_b)
    print("k1 = k^e1 mod n1 =", encrypted_key)
    print("S1 = S^e1 mod n1 =", encrypted_signature)
    print("Передається пара (k1, S1).")
    print()

    print("КРОК 3. Абонент B розшифровує отримані значення своїм ключем d1:")
    received_key = Decrypt(encrypted_key, private_b)
    received_signature = Decrypt(encrypted_signature, private_b)
    print("k' = k1^d1 mod n1 =", received_key)
    print("S' = S1^d1 mod n1 =", received_signature)
    print()

    print("КРОК 4. Абонент B перевіряє підпис відкритим ключем A (e, n):")
    print("S'^e mod n =", Verify(received_key, received_signature, public_a))
    print("k' == k:", received_key == key)
    print()

    print("Результат ReceiveKey():")
    result = ReceiveKey(encrypted_key, encrypted_signature, private_b, public_a)
    print("  відновлений ключ =", result)
    print("  ключ прийнято:", result == key)
    print()

    print("ПЕРЕВІРКА ВІДХИЛЕННЯ СПОТВОРЕНОГО ПІДПИСУ")
    broken_signature = (encrypted_signature + 1) % public_b[0]
    print("  S1 змінено на S1 + 1")
    print(
        "  ReceiveKey() повертає:",
        ReceiveKey(encrypted_key, broken_signature, private_b, public_a),
    )
    print()
    print("Конфіденційність забезпечують ключі абонента B (e1, n1) та d1,")
    print("справжність відправника — ключі абонента A (e, n) та d.")


if __name__ == "__main__":
    main()
