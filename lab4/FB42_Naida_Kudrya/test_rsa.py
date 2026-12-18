from common import (
    Decrypt,
    Encrypt,
    GenerateKeyPair,
    ReceiveKey,
    SendKey,
    Sign,
    Verify,
    generate_prime,
    gcd,
    miller_rabin,
    mod_inverse,
    mod_pow,
    trial_division,
)


def check(name: str, condition: bool) -> None:
    status = "OK" if condition else "FAIL"
    print(f"[{status}] {name}")
    if not condition:
        raise AssertionError(name)


def main() -> None:
    print("САМОПЕРЕВІРКА РЕАЛІЗАЦІЇ")
    print()

    check("mod_pow(2, 10, 1000) == 24", mod_pow(2, 10, 1000) == 24)
    check("mod_pow(7, 0, 13) == 1", mod_pow(7, 0, 13) == 1)
    check("mod_inverse(3, 11) == 4", mod_inverse(3, 11) == 4)
    check("gcd(240, 46) == 2", gcd(240, 46) == 2)
    check("trial_division(91) == 7", trial_division(91) == 7)

    primes = (2, 3, 5, 17, 97, 7919, 104729)
    composites = (1, 4, 9, 15, 21, 91, 561, 1105)
    check("прості числа розпізнано", all(miller_rabin(p, 20)[0] for p in primes))
    check("складені числа відхилено", all(not miller_rabin(c, 20)[0] for c in composites))

    p = 1000003
    q = 1000033
    e = 65537
    public, private = GenerateKeyPair(p, q, e)
    n = public[0]
    message = 123456789
    check("шифрування/розшифрування", Decrypt(Encrypt(message, public), private) == message)
    check("підпис/перевірка", Verify(message, Sign(message, private), public))
    check("підпис не проходить для іншого M", not Verify(message + 1, Sign(message, private), public))

    p1, q1 = 1000037, 1000039
    public_b, private_b = GenerateKeyPair(p1, q1, e)
    check("n <= n1 для протоколу", public[0] <= public_b[0])

    key = 424242
    encrypted_key, encrypted_signature = SendKey(key, private, public_b)
    check(
        "протокол передає ключ",
        ReceiveKey(encrypted_key, encrypted_signature, private_b, public) == key,
    )
    check(
        "протокол відхиляє змінений підпис",
        ReceiveKey(encrypted_key, encrypted_signature + 1, private_b, public) is None,
    )

    big_prime, _ = generate_prime(128, rounds=20)
    check("згенероване 128-бітне число просте", miller_rabin(big_prime, 20)[0])
    check("довжина згенерованого числа 128 біт", big_prime.bit_length() == 128)

    print()
    print("Усі перевірки пройдено успішно.")


if __name__ == "__main__":
    main()
