"""Допоміжні команди для перевірки з http://asymcryptwebservice.appspot.com/?section=rsa
Усі числа - у hex (без 0x). Ключі абонентів беруться з keys.json.

Приклади:
  python web_test.py show
  python web_test.py encrypt <server_n> <server_e> <message_hex>
  python web_test.py decrypt A <ciphertext_hex>
  python web_test.py sign A <message_hex>
  python web_test.py verify <server_n> <server_e> <message_hex> <signature_hex>
  python web_test.py sendkey <server_n1> <server_e1> <k_hex>          (A -> сервер)
  python web_test.py receivekey B <server_n> <server_e> <k1_hex> <S1_hex>  (сервер -> B)
"""
import sys
from rsa_lab import (load_keys, Encrypt, Decrypt, Sign, Verify, SendKey, ReceiveKey)


def h(x):
    return hex(x)[2:]


def i(s):
    return int(s, 16)


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        return
    cmd, a = sys.argv[1], sys.argv[2:]
    keys = load_keys()
    if cmd == "show":
        for name in ("A", "B"):
            (n, e), (d, p, q) = keys[name]
            print(f"{name}: n={h(n)}\n   e={h(e)}\n   d={h(d)}")
    elif cmd == "encrypt":
        print(h(Encrypt(i(a[2]), (i(a[0]), i(a[1])))))
    elif cmd == "decrypt":
        (n, e), (d, _, _) = keys[a[0]]
        print(h(Decrypt(i(a[1]), d, n)))
    elif cmd == "sign":
        (n, e), (d, _, _) = keys[a[0]]
        print(h(Sign(i(a[1]), d, n)))
    elif cmd == "verify":
        print(Verify(i(a[2]), i(a[3]), (i(a[0]), i(a[1]))))
    elif cmd == "sendkey":
        (n, e), (d, _, _) = keys["A"]
        k1, S1 = SendKey(i(a[2]), d, n, (i(a[0]), i(a[1])))
        print("key1      =", h(k1))
        print("signature1 =", h(S1))
        print("(підпис S для довідки):", h(Sign(i(a[2]), d, n)))
    elif cmd == "receivekey":
        (n1, e1), (d1, _, _) = keys[a[0]]
        k, S, ok = ReceiveKey(i(a[3]), i(a[4]), d1, n1, (i(a[1]), i(a[2])))
        print("k =", h(k) if k is not None else None)
        print("S =", h(S) if S is not None else None)
        print("перевірки (n1>=n, 0<k<n, k == S^e mod n):", ok)
    else:
        print(__doc__)


if __name__ == "__main__":
    main()
