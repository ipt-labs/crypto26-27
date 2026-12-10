from lab43 import load_keys_from_json
from lab44 import Encrypt, Decrypt, Sign, Verify, to_hex
import random

keys = load_keys_from_json("rsa_keys.json")
pub_a, priv_a = keys["A"]
n_a, e_a = pub_a

print("=== Дані локального абонента A ===")
print(f"Modulus (hex)         : {to_hex(n_a)}")
print(f"Public exponent (hex) : {to_hex(e_a)}")

# 1. Зашифрувати локально для сервера / перевірити підпис сервера
print("\n[1] Введіть ключ сервера (Key size = 512 або 1024):")
srv_n = int(input("Server Modulus (hex): ").strip(), 16)
srv_e = int(input("Server Public exponent (hex): ").strip(), 16)

# Повідомлення має бути меншим за обидва модулі
msg_for_srv = random.randint(1, min(n_a, srv_n) - 1)
c_for_srv = Encrypt(msg_for_srv, (srv_n, srv_e))
print(f"\nПовідомлення M (hex)          : {to_hex(msg_for_srv)}")
print(f"Зашифровано для сервера (hex) : {to_hex(c_for_srv)}")

# 2. Розшифрувати локально шифротекст, створений сервером для нашого pub_a
c_from_srv_hex = input("\n[2] Вставте Ciphertext (hex), отриманий на сервері: ").strip()
if c_from_srv_hex:
    m_dec = Decrypt(int(c_from_srv_hex, 16), priv_a)
    print(f"Розшифровано локально M (hex) : {to_hex(m_dec)}")

# 3. Підписати локально, щоб перевірити на сервері
_, sig_local = Sign(msg_for_srv, priv_a)
print("\n[3] Для перевірки нашого підпису на сервері:")
print(f"Message (hex)         : {to_hex(msg_for_srv)}")
print(f"Signature (hex)       : {to_hex(sig_local)}")
print(f"Modulus (hex)         : {to_hex(n_a)}")
print(f"Public exponent (hex) : {to_hex(e_a)}")

# 4. Перевірити локально підпис, згенерований сервером
srv_msg_hex = input("\n[4] Вставте Message (hex), підписане сервером: ").strip()
srv_sig_hex = input("    Вставте Signature (hex), отриманий на сервері: ").strip()
if srv_msg_hex and srv_sig_hex:
    ok = Verify((int(srv_msg_hex, 16), int(srv_sig_hex, 16)), (srv_n, srv_e))
    print(f"Результат локальної перевірки підпису сервера: {ok}")