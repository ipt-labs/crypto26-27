from common import load, SendKey, private

A = load("keys.json")["A"]

n = int(input("Modulus сервера: "), 16)
e = int("10001", 16)

k = 12345
k1, S1 = SendKey(k, private(A), (n, e))

print("\nn_A <= n_server:", A["n"] <= n)
print("Початковий ключ =", k)
print("Key =", format(k1, "X"))
print("Signature =", format(S1, "X"))
print("Modulus =", format(A["n"], "X"))
print("Public exponent =", format(A["e"], "X"))