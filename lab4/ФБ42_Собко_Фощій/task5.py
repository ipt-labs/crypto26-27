import random
from common import (
    Encrypt, Decrypt, Sign, Verify, SendKey, ReceiveKey,
    public, private, load, save
)
keys = load("keys.json")
A, B = keys["A"], keys["B"]
k = random.randrange(1, A["n"])
S = Sign(k, private(A))
k1, S1 = SendKey(k, private(A), public(B))
print("Відправник A:")
print("k =", k)
print("S =", S)
print("\nПередавання відкритим каналом:")
print("k1 =", k1)
print("S1 =", S1)

received = ReceiveKey((k1, S1), private(B), public(A))
received_S = Decrypt(S1, private(B))
valid = Verify(received, received_S, public(A))
print("\nОдержувач B:")
print("Відновлений k =", received)
print("Відновлений S =", received_S)
print("Ключ збігається:", received == k)
print("Підпис правильний:", valid)
assert received == k and received_S == S and valid
changed = k % (A["n"] - 1) + 1
try:
    ReceiveKey((Encrypt(changed, public(B)), S1), private(B), public(A))
    rejected = False
except ValueError:
    rejected = True
print("Підмінений ключ відхилено:", rejected)
assert rejected

save("protocol.json", dict(k=k, S=S, k1=k1, S1=S1,
                           received=received, received_S=received_S,
                           valid=valid, rejected=rejected))