import random
from pathlib import Path

from common import Decrypt, Encrypt, Sign, Verify, load_keys


def main() -> None:
    filename = Path(__file__).resolve().with_name("keys.txt")
    public_a, private_a, public_b, private_b = load_keys(filename)

    random.seed(7)
    message = random.randrange(2, min(public_a[0], public_b[0]))

    print("ЗАВДАННЯ 4. ШИФРУВАННЯ, РОЗШИФРУВАННЯ ТА ЦИФРОВИЙ ПІДПИС")
    print()
    print("ВІДКРИТЕ ПОВІДОМЛЕННЯ")
    print("M =", message)
    print()

    print("ШИФРУВАННЯ ДЛЯ АБОНЕНТА A")
    ciphertext_a = Encrypt(message, public_a)
    decrypted_a = Decrypt(ciphertext_a, private_a)
    print("C_A = M^e mod n =", ciphertext_a)
    print("M_A = C_A^d mod n =", decrypted_a)
    print("M_A == M:", decrypted_a == message)
    print()

    print("ШИФРУВАННЯ ДЛЯ АБОНЕНТА B")
    ciphertext_b = Encrypt(message, public_b)
    decrypted_b = Decrypt(ciphertext_b, private_b)
    print("C_B = M^e1 mod n1 =", ciphertext_b)
    print("M_B = C_B^d1 mod n1 =", decrypted_b)
    print("M_B == M:", decrypted_b == message)
    print()

    print("ЦИФРОВИЙ ПІДПИС АБОНЕНТА A")
    signature_a = Sign(message, private_a)
    print("S_A = M^d mod n =", signature_a)
    print("Підписане повідомлення (M, S_A):", (message, signature_a))
    print("Підпис A правильний:", Verify(message, signature_a, public_a))
    print()

    print("ЦИФРОВИЙ ПІДПИС АБОНЕНТА B")
    signature_b = Sign(message, private_b)
    print("S_B = M^d1 mod n1 =", signature_b)
    print("Підписане повідомлення (M, S_B):", (message, signature_b))
    print("Підпис B правильний:", Verify(message, signature_b, public_b))
    print()

    print("ПЕРЕВІРКА ЗМІНЕНОГО ПОВІДОМЛЕННЯ")
    modified_message = message - 1
    print("Змінене M =", modified_message)
    print(
        "Перевірка підпису A:",
        Verify(modified_message, signature_a, public_a),
    )
    print(
        "Перевірка підпису B:",
        Verify(modified_message, signature_b, public_b),
    )


if __name__ == "__main__":
    main()
