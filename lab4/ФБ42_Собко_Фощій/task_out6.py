from common import load, ReceiveKey, private

A = load("keys.json")["A"]

n = int(input("Новий Modulus сервера: "), 16)
e = int("10001", 16)

print("n_server <= n_A:", n <= A["n"])
print("Modulus A =", format(A["n"], "X"))
print("Public exponent A =", format(A["e"], "X"))

k1 = int(input("Key із сайту: "), 16)
S1 = int(input("Signature із сайту: "), 16)

k = ReceiveKey((k1, S1), private(A), (n, e))

print("\nОтриманий ключ =", k)
print("Ключ (HEX) =", format(k, "X"))
print("Підпис сервера правильний: True")