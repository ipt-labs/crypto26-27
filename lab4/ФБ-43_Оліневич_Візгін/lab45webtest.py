import random
from lab43 import load_keys_from_json
from lab44 import to_hex
from lab45 import SendKey, ReceiveKey

keys = load_keys_from_json("rsa_keys.json")
pub_a, priv_a = keys["A"]
pub_b, priv_b = keys["B"]
n_a, e_a = pub_a
n_b, e_b = pub_b

# А) Локальний A відправляє ключ на сервер
print("=== [A] Відправлення ключа від локального A до сервера ===")
srv_n = int(input("Server Modulus (hex, 1024 біт): ").strip(), 16)
srv_e = int(input("Server Public exponent (hex): ").strip(), 16)

k_local = random.randint(1, n_a - 1)
k1_out, S1_out = SendKey(k_local, priv_a, (srv_n, srv_e))

print("\nВведіть на сайті у вкладці 'Receive key':")
print(f"  Key (k1)             : {to_hex(k1_out)}")
print(f"  Signature (S1)       : {to_hex(S1_out)}")
print(f"  Modulus (n_A)        : {to_hex(n_a)}")
print(f"  Public exponent (e_A): {to_hex(e_a)}")
print(f"Очікуваний розшифрований Key на сервері: {to_hex(k_local)}")
print("Очікуване поле Verification: true")

# Б) Сервер відправляє ключ локальному B
print("\n=== [Б] Отримання ключа локальним B від сервера ===")
srv_n_256 = int(input("Server Modulus (hex, 256 біт): ").strip(), 16)
srv_e_256 = int(input("Server Public exponent (hex): ").strip(), 16)

print(f"  Modulus (n_B)        : {to_hex(n_b)}")
print(f"  Public exponent (e_B): {to_hex(e_b)}")

k1_in = int(input("\nВставте отриманий Key (hex): ").strip(), 16)
S1_in = int(input("Вставте отриманий Signature (hex): ").strip(), 16)

k_recv, valid = ReceiveKey((k1_in, S1_in), priv_b, (srv_n_256, srv_e_256))
print(f"\nРозшифрований локально ключ k (hex) : {to_hex(k_recv)}")
print(f"Автентифікація відправника (сервера): {valid}")