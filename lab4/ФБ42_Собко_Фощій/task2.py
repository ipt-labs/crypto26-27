from common import generate_prime, print_candidates, print_trace, save
records = []
while len(records) < 4:
    p, log, trace = generate_prime()

    if p not in [r["value"] for r in records]:
        records.append({"value": p, "log": log, "trace": trace})
a, b = records[:2], records[2:]
if a[0]["value"] * a[1]["value"] > b[0]["value"] * b[1]["value"]:
    a, b = b, a
data = dict(zip(("p", "q", "p1", "q1"), a + b))

for name, record in data.items():
    print("\nГенерація", name)
    print_candidates(record["log"])
    print(name, "=", record["value"])
    print("Довжина:", record["value"].bit_length(), "біт")

p, q, p1, q1 = (r["value"] for r in data.values())
print("\nn =", p * q)
print("n1 =", p1 * q1)
print("n <= n1:", p * q <= p1 * q1)

assert p * q <= p1 * q1
assert len({p, q, p1, q1}) == 4
assert all(x.bit_length() >= 256 for x in (p, q, p1, q1))
print("\nПроміжні результати для p:")
print_trace(data["p"]["trace"])
save("primes.json", data)