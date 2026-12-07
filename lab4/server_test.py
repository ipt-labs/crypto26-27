# -*- coding: utf-8 -*-
"""
Перевірка реалізації через тестовий сервер
http://asymcryptwebservice.appspot.com/?section=rsa

Скрипт інтерактивний: генерує ВАШУ пару ключів, друкує значення у hex
і просить ввести (скопіювати) значення, які видав сервер.
Сервер працює з hex-числами без префікса 0x.

Запуск:  python server_test.py
"""

import random
from rsa_lab import (random_prime, GenerateKeyPair, Encrypt, Decrypt,
                     Sign, Verify, SendKey, ReceiveKey, to_hex)


def ask_hex(prompt):
    """Зчитує hex-число з клавіатури."""
    return int(input(prompt).strip(), 16)


def text_to_int(text):
    """Текст -> байти (UTF-8) -> число."""
    return int.from_bytes(text.encode("utf-8"), "big")


def int_to_text(x):
    """Число -> байти -> текст (UTF-8)."""
    data = x.to_bytes((x.bit_length() + 7) // 8, "big")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        return "(це не текст, дивіться hex)"


def ask_text(prompt, n):
    """Зчитує текстове повідомлення і перевіряє, що воно менше за модуль n."""
    while True:
        text = input(prompt)
        M = text_to_int(text)
        if 0 < M < n:
            return text, M
        print("Повідомлення задовге для цього ключа, введіть коротше.")


def main():
    bits = 256                                   # біт на кожне просте -> n ~ 512 біт
    while True:
        p, q = random_prime(bits), random_prime(bits)
        try:
            (d, _, _), (n, e) = GenerateKeyPair(p, q)
            break
        except ValueError:
            print("gcd(e, phi(n)) != 1 - генеруємо прості числа заново")

    print("Ваш відкритий ключ (вставляйте в поля Modulus / Public exponent):")
    print("  Modulus (n)         :", to_hex(n))
    print("  Public exponent (e) :", to_hex(e))
    print(f"  Розмір n: {n.bit_length()} біт")

    print("\nСпочатку на сайті натисніть 'Get server key' (наприклад, 512 біт)")
    print("і введіть отриманий ключ сервера.")
    server_n = ask_hex("  Server modulus (hex)  : ")
    server_e = ask_hex("  Server exponent (hex) : ")
    server_pub = (server_n, server_e)

    while True:
        print("""
Оберіть перевірку:
 1 - Encrypt: я шифрую для сервера, сервер розшифровує
 2 - Decrypt: сервер шифрує для мене, я розшифровую
 3 - Sign:    я підписую, сервер перевіряє (Verify на сайті)
 4 - Verify:  сервер підписує, я перевіряю
 5 - SendKey: я надсилаю ключ серверу (на сайті Receive key)
 6 - ReceiveKey: сервер надсилає ключ мені (на сайті Send key)
 7 - ввести новий ключ сервера
 0 - вихід""")
        choice = input("> ").strip()

        if choice == "1":
            text, M = ask_text("Введіть повідомлення (текст): ", server_n)
            print("Message (hex)    :", to_hex(M))
            print("Ciphertext (hex) :", to_hex(Encrypt(M, server_pub)))
            print("-> На сайті: Decryption, вставте Ciphertext, тип Text.")
            print(f"   Сайт має показати: {text}")

        elif choice == "2":
            print("-> На сайті: Encryption, вставте ваш Modulus і Exponent,")
            print("   введіть будь-який текст, тип Text.")
            C = ask_hex("Ciphertext від сервера (hex): ")
            M = Decrypt(C, d, n)
            print("Розшифровано (hex) :", to_hex(M))
            print("Розшифровано (текст):", int_to_text(M))
            print("   Текст має збігтися з тим, що ви ввели на сайті.")

        elif choice == "3":
            text, M = ask_text("Введіть повідомлення (текст): ", n)
            _, S = Sign(M, d, n)
            print("Message         :", text)
            print("Signature (hex) :", to_hex(S))
            print("-> На сайті: Verify, тип Text, вставте Message, Signature,")
            print("   ваш Modulus і Exponent.")

        elif choice == "4":
            print("-> На сайті: Sign, введіть будь-який текст, тип Text.")
            text = input("Той самий текст, що на сайті: ")
            M = text_to_int(text)
            S = ask_hex("Signature (hex): ")
            print("Підпис сервера вірний:", Verify(M, S, server_pub))

        elif choice == "5":
            # Умова протоколу: модуль одержувача (сервера) >= нашого модуля
            if server_n < n:
                print("Потрібно server n >= ваш n. Візьміть ключ сервера більшого")
                print("розміру (напр. 1024 біт) через пункт 7.")
                continue
            k = random.randint(1, n - 1)
            k1, S1 = SendKey(k, d, n, server_pub)
            print("Ключ k (hex)        :", to_hex(k))
            print("Key k1 (hex)        :", to_hex(k1))
            print("Signature S1 (hex)  :", to_hex(S1))
            print("-> На сайті: Receive key, вставте Key, Signature, ваш Modulus")
            print("   і Exponent. Сервер має повернути k і підтвердити підпис.")

        elif choice == "6":
            # Тут відправник - сервер, тому потрібно ваш n >= server n
            if n < server_n:
                print("Потрібно ваш n >= server n. Візьміть ключ сервера меншого")
                print("розміру (напр. 256 біт) через пункт 7.")
                continue
            print("-> На сайті: Send key, вставте ваш Modulus і Exponent.")
            k1 = ask_hex("Key (hex)       : ")
            S1 = ask_hex("Signature (hex) : ")
            k, valid = ReceiveKey(k1, S1, d, n, server_pub)
            print("Отриманий ключ k (hex):", to_hex(k))
            print("Підпис сервера вірний :", valid)

        elif choice == "7":
            server_n = ask_hex("  Server modulus (hex)  : ")
            server_e = ask_hex("  Server exponent (hex) : ")
            server_pub = (server_n, server_e)

        elif choice == "0":
            break


if __name__ == "__main__":
    main()
