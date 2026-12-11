from common import GenerateKeyPair, gcd, load, save

data = load("primes.json")
keys = {}

for label, a, b in (("A", "p", "q"), ("B", "p1", "q1")):
    p, q = data[a]["value"], data[b]["value"]
    (n, e), (d, p, q) = GenerateKeyPair(p, q)
    phi = (p - 1) * (q - 1)
    keys[label] = dict(p=p, q=q, n=n, phi=phi, e=e, d=d)
    print("\nАбонент", label)
    for name, value in keys[label].items():
        print(name, "=", value)

    checks = {
        "p != q": p != q,
        "n = p*q": n == p*q,
        "phi = (p-1)*(q-1)": phi == (p-1)*(q-1),
        "2 <= e < phi": 2 <= e < phi,
        "gcd(e, phi) = 1": gcd(e, phi) == 1,
        "0 < d < phi": 0 < d < phi,
        "e*d mod phi = 1": e*d % phi == 1
    }
    for name, ok in checks.items():
        print(name, ":", ok)
    assert all(checks.values())
print("\nn_A <= n_B:", keys["A"]["n"] <= keys["B"]["n"])
assert keys["A"]["n"] <= keys["B"]["n"]
save("keys.json", keys)