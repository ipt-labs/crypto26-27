"""Комп’ютерний практикум № 4, ФБ-41, бригада № 7. Запуск: python main.py."""

import argparse
import json
import sys
from pathlib import Path

from prime import RNG, ROUNDS, gcd, generate_prime
from rsa import Decrypt, Encrypt, GenerateKeyPair, ReceiveKey, SendKey, Sign, Verify


BITS = 256


def hexnum(value):
    return format(value, "x")


def choose_primes():
    chosen = []
    used = set()
    while len(chosen) < 4:
        candidate, rounds, rejected = generate_prime(BITS, ROUNDS)
        if candidate not in used:
            chosen.append((candidate, rounds, rejected))
            used.add(candidate)
    pairs = [chosen[:2], chosen[2:]]
    pairs.sort(key=lambda pair: pair[0][0] * pair[1][0])
    return dict(zip(("A", "B"), pairs))


def capture_search(pair_by_owner):
    all_rejected = []
    # Для звіту беремо короткий ланцюжок із принаймні одним піднесенням до
    # квадрата, якщо такий трапився серед фактично виконаних раундів.
    possible_traces = []
    for owner, pair in pair_by_owner.items():
        for field, (n, records, rejected) in zip(("p", "q"), pair):
            for item in rejected:
                entry = {**item, "candidate": hexnum(item["candidate"]),
                         "owner": owner, "field": field}
                if "witness" in item:
                    entry["witness"] = hexnum(item["witness"])
                all_rejected.append(entry)
            for record in records:
                possible_traces.append((owner, field, n, record))

    def trace_order(item):
        length = len(item[3]["residues"])
        return (length == 1, length)

    owner, field, n, record = min(possible_traces, key=trace_order)
    trace = {
        **record, "owner": owner, "field": field, "n": hexnum(n),
        "t": hexnum(record["t"]), "a": hexnum(record["a"]),
        "residues": [hexnum(y) for y in record["residues"]],
    }
    return all_rejected, trace


def describe_key(public, private, pair):
    n, e = public
    d, p, q = private
    phi = (p - 1) * (q - 1)
    p_records, q_records = pair[0][1], pair[1][1]
    checks = {
        "p_bits": p.bit_length(), "q_bits": q.bit_length(),
        "n_bits": n.bit_length(),
        "p_rounds_passed": len(p_records), "q_rounds_passed": len(q_records),
        "distinct": p != q, "product": n == p * q,
        "e_in_range": 1 < e < phi, "d_in_range": 1 <= d < phi,
        "gcd_e_phi": gcd(e, phi), "ed_mod_phi": e * d % phi,
    }
    if not (checks["p_bits"] == checks["q_bits"] == BITS
            and checks["p_rounds_passed"] == checks["q_rounds_passed"] == ROUNDS
            and checks["distinct"] and checks["product"] and checks["e_in_range"]
            and checks["d_in_range"] and checks["gcd_e_phi"] == checks["ed_mod_phi"] == 1):
        raise ArithmeticError("Перевірка параметрів ключа не пройшла.")
    return {
        "n": hexnum(n), "e": hexnum(e), "d": hexnum(d),
        "p": hexnum(p), "q": hexnum(q), "phi": hexnum(phi),
        "bases_p": [hexnum(r["a"]) for r in p_records],
        "bases_q": [hexnum(r["a"]) for r in q_records], "checks": checks,
    }


def run_experiment():
    pairs = choose_primes()
    rejected, trace = capture_search(pairs)
    keys, profiles = {}, {}
    for owner, pair in pairs.items():
        p, q = pair[0][0], pair[1][0]
        public, private = GenerateKeyPair(p, q)
        keys[owner] = (public, private)
        profiles[owner] = describe_key(public, private, pair)

    pub_a, priv_a = keys["A"]
    pub_b, priv_b = keys["B"]
    m = RNG.randrange(1, pub_a[0])
    message = {"M": hexnum(m)}
    for owner, (public, private) in keys.items():
        ciphertext = Encrypt(m, public)
        restored = Decrypt(ciphertext, private)
        signature = Sign(m, private)
        verified = Verify(m, signature, public)
        if restored != m or not verified:
            raise ArithmeticError("Шифрування або підпис не пройшли перевірку.")
        message[owner] = {
            "C": hexnum(ciphertext), "M_recovered": hexnum(restored),
            "S": hexnum(signature), "verified": verified,
        }

    k = RNG.randrange(1, pub_a[0])
    k1, s1 = SendKey(k, priv_a, pub_b)
    received = ReceiveKey(k1, s1, priv_b, pub_a)
    signed = Sign(k, priv_a)
    recovered_signature = Decrypt(s1, priv_b)
    verified = Verify(received, recovered_signature, pub_a)
    if not (received == k and recovered_signature == signed and verified):
        raise ArithmeticError("Помилка під час передачі ключа.")
    transport = {
        "k": hexnum(k), "S": hexnum(signed), "k1": hexnum(k1), "S1": hexnum(s1),
        "k_recovered": hexnum(received), "S_recovered": hexnum(recovered_signature),
        "verified": verified, "accepted": received == k,
    }
    return {
        "bits": BITS, "rounds": ROUNDS, "base": 16, "keys": profiles,
        "rejected": rejected, "trace": trace, "message": message,
        "transport": transport,
    }


def show(data):
    print("ФБ-41 · Бригада № 7 · RSA")
    print("Довжина множників:", data["bits"], "біт. Раундів:", data["rounds"])
    print("Великі числа записано в шістнадцятковій системі.")
    for owner, key in data["keys"].items():
        print(f"\nАбонент {owner}")
        for field in ("p", "q", "n", "phi", "e", "d", "checks"):
            print(f"{field} = {key[field]}")
    items = data["rejected"]
    print("\nВідхилено кандидатів:", len(items))
    for reason in ("trial_division", "miller_rabin"):
        examples = [item for item in items if item["reason"] == reason]
        print(reason, "—", len(examples))
        if examples:
            print(json.dumps(examples[0], ensure_ascii=False))
    for label, field in (("Раунд Міллера–Рабіна", "trace"),
                         ("Повідомлення", "message"), ("Передача ключа A → B", "transport")):
        print(f"\n{label}")
        print(json.dumps(data[field], indent=2, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    flags = parser.add_mutually_exclusive_group()
    flags.add_argument("--save", metavar="FILE", type=Path,
                       help="Згенерувати новий приклад і зберегти повний журнал у JSON.")
    flags.add_argument("--show", metavar="FILE", type=Path,
                       help="Вивести раніше збережений приклад із JSON.")
    options = parser.parse_args()
    if options.show:
        data = json.loads(options.show.read_text(encoding="utf-8"))
    else:
        data = run_experiment()
        if options.save:
            options.save.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    show(data)


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    main()
