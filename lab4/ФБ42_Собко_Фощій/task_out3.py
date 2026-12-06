from common import load, Sign, private

A = load("keys.json")["A"]

M = 12345
S = Sign(M, private(A))

print("Modulus =", format(A["n"], "X"))
print("Public exponent =", format(A["e"], "X"))
print("Message =", format(M, "X"))
print("Signature =", format(S, "X"))