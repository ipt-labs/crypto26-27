from common import load, Decrypt, private

A = load("keys.json")["A"]

print("Відкритий ключ абонента A:")
print("Modulus =", format(A["n"], "X"))
print("Public exponent =", format(A["e"], "X"))

C = int(input("\nВведіть Ciphertext із сайту: "), 16)
M = Decrypt(C, private(A))

print("\nРозшифроване M =", M)
print("M (HEX) =", format(M, "X"))
print("Результат правильний:", M == 12345)