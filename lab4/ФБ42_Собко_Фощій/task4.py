import random
from common import Encrypt, Decrypt, Sign, Verify, public, private, load, save

keys = load("keys.json")
M = random.randrange(1, keys["A"]["n"])
results = {}

for label, key in keys.items():
    pub, priv = public(key), private(key)

    C = Encrypt(M, pub)
    recovered = Decrypt(C, priv)
    S = Sign(M, priv)
    valid = Verify(M, S, pub)
    changed = Verify((M + 1) % key["n"], S, pub)

    print("\nАбонент", label)
    print("M =", M)
    print("C =", C)
    print("Розшифроване M =", recovered)
    print("S =", S)
    print("Розшифрування правильне:", M == recovered)
    print("Підпис правильний:", valid)
    print("Підпис зміненого повідомлення:", changed)

    assert M == recovered and valid and not changed

    results[label] = dict(M=M, C=C, recovered=recovered, S=S,
                          valid=valid, changed_valid=changed)

save("messages.json", results)