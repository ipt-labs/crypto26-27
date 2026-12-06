from common import Verify

n = int(input("Modulus сервера: "), 16)
e = int("10001", 16)
S = int(input("Signature сервера: "), 16)

M = 12345

print("\nMessage =", M)
print("Message (HEX) =", format(M, "X"))
print("Підпис сервера правильний:", Verify(M, S, (n, e)))