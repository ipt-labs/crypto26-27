from common import (
    mod_pow, inverse, miller_rabin, generate_prime,
    GenerateKeyPair, Encrypt, Decrypt, Sign, Verify,
    SendKey, ReceiveKey
)
assert inverse(17, 3120) == 2753
assert mod_pow(7, 123, 97) == pow(7, 123, 97)
for n in (2, 3, 97, 101, 127):
    assert miller_rabin(n)[0]
for n in (1, 4, 15, 561, 1105, 2047):
    assert not miller_rabin(n)[0]
p, _, _ = generate_prime()
assert p.bit_length() == 256
assert miller_rabin(p)[0]
pub_a, secret_a = GenerateKeyPair(101, 113)
pub_b, secret_b = GenerateKeyPair(127, 131)
priv_a = (pub_a[0], secret_a[0])
priv_b = (pub_b[0], secret_b[0])
M = 1234
assert Encrypt(65, (3233, 17)) == 2790
assert Decrypt(Encrypt(M, pub_a), priv_a) == M
S = Sign(M, priv_a)
assert Verify(M, S, pub_a)
assert not Verify(M + 1, S, pub_a)
packet = SendKey(M, priv_a, pub_b)
assert ReceiveKey(packet, priv_b, pub_a) == M
print("Усі тести пройдено успішно")