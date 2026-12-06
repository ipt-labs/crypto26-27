from common import Encrypt
server_n = int(input("Введіть Modulus сервера: "), 16)
server_e = int("10001", 16)
server_pub = (server_n, server_e)
M = 12345
C = Encrypt(M, server_pub)
print("\nШифрування для сервера:")
print("Довжина модуля:", server_n.bit_length())
print("M =", M)
print("M (HEX) =", format(M, "X"))
print("C (HEX) =", format(C, "X"))