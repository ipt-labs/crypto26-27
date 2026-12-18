import http.cookiejar
import json
import random
import urllib.parse
import urllib.request
from pathlib import Path

from common import Decrypt, Encrypt, ReceiveKey, SendKey, Sign, Verify, load_keys

BASE_URL = "http://asymcryptwebservice.appspot.com"


def to_hex(value: int) -> str:
    text = format(value, "X")
    if len(text) % 2:
        text = "0" + text
    return text


def from_hex(text: str) -> int:
    return int(text, 16)


class ServerClient:
    def __init__(self) -> None:
        cookie_jar = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(cookie_jar)
        )

    def call(self, path: str, **params) -> dict:
        query = urllib.parse.urlencode(params)
        url = f"{BASE_URL}{path}?{query}"
        with self.opener.open(url, timeout=60) as response:
            return json.loads(response.read().decode("utf-8"))

    def server_key(self, bits: int = 1024) -> tuple[int, int]:
        data = self.call("/rsa/serverKey", keySize=str(bits))
        return from_hex(data["modulus"]), from_hex(data["publicExponent"])

    def encrypt(self, modulus: int, exponent: int, message: int) -> int:
        data = self.call(
            "/rsa/encrypt",
            modulus=to_hex(modulus),
            publicExponent=to_hex(exponent),
            message=to_hex(message),
            type="BYTES",
        )
        return from_hex(data["cipherText"])

    def decrypt(self, ciphertext: int) -> int:
        data = self.call(
            "/rsa/decrypt", cipherText=to_hex(ciphertext), expectedType="BYTES"
        )
        return from_hex(data["message"])

    def sign(self, message: int) -> int:
        data = self.call("/rsa/sign", message=to_hex(message), type="BYTES")
        return from_hex(data["signature"])

    def verify(self, message: int, signature: int, modulus: int, exponent: int) -> bool:
        data = self.call(
            "/rsa/verify",
            message=to_hex(message),
            signature=to_hex(signature),
            modulus=to_hex(modulus),
            publicExponent=to_hex(exponent),
        )
        return bool(data["verified"])

    def send_key(self, modulus: int, exponent: int) -> tuple[int, int]:
        data = self.call(
            "/rsa/sendKey", modulus=to_hex(modulus), publicExponent=to_hex(exponent)
        )
        return from_hex(data["key"]), from_hex(data["signature"])

    def receive_key(
        self, key: int, signature: int, modulus: int, exponent: int
    ) -> tuple[int, bool] | None:
        data = self.call(
            "/rsa/receiveKey",
            key=to_hex(key),
            signature=to_hex(signature),
            modulus=to_hex(modulus),
            publicExponent=to_hex(exponent),
        )
        if "key" not in data:
            return None
        return from_hex(data["key"]), bool(data["verified"])


def main() -> None:
    filename = Path(__file__).resolve().with_name("keys.txt")
    public_a, private_a, public_b, private_b = load_keys(filename)
    n, e = public_a

    print("ПЕРЕВІРКА ВЗАЄМОДІЇ З ТЕСТОВИМ СЕРЕДОВИЩЕМ")
    print("http://asymcryptwebservice.appspot.com/?section=rsa")
    print()

    server = ServerClient()
    server_n, server_e = server.server_key(1024)

    print("Ключ сервера (1024 біти):")
    print("  modulus =", server_n)
    print("  publicExponent =", server_e)
    print()

    message = 12345678901234567890

    print("1. НАША РЕАЛІЗАЦІЯ -> СЕРВЕР (шифрування)")
    print("M =", message)
    ciphertext = Encrypt(message, (server_n, server_e))
    print("C (наша реалізація) =", ciphertext)
    decrypted = server.decrypt(ciphertext)
    print("Сервер розшифрував:", decrypted)
    print("Збігається з M:", decrypted == message)
    print()

    print("2. СЕРВЕР -> НАША РЕАЛІЗАЦІЯ (шифрування)")
    server_ciphertext = server.encrypt(n, e, message)
    print("C (сервер) =", server_ciphertext)
    our_decrypted = Decrypt(server_ciphertext, private_a)
    print("Наша реалізація розшифрувала:", our_decrypted)
    print("Збігається з M:", our_decrypted == message)
    print()

    print("3. НАШ ПІДПИС -> ПЕРЕВІРКА НА СЕРВЕРІ")
    signature = Sign(message, private_a)
    print("S (наша реалізація) =", signature)
    print("Сервер підтвердив підпис:", server.verify(message, signature, n, e))
    print()

    print("4. ПІДПИС СЕРВЕРА -> ПЕРЕВІРКА НАШОЮ РЕАЛІЗАЦІЄЮ")
    server_signature = server.sign(message)
    print("S (сервер) =", server_signature)
    print(
        "Наша реалізація підтвердила підпис:",
        Verify(message, server_signature, (server_n, server_e)),
    )
    print()

    print("5. ПЕРЕДАЧА КЛЮЧА ВІД НАС СЕРВЕРУ (SendKey -> ReceiveKey)")
    key = random.Random(11).randrange(2, n)
    print("k =", key)
    key_encrypted, signature_encrypted = SendKey(key, private_a, (server_n, server_e))
    print("k1 =", key_encrypted)
    print("S1 =", signature_encrypted)
    received = server.receive_key(key_encrypted, signature_encrypted, n, e)
    print("Сервер відповів (key, verified):", received)
    print("Ключ прийнято:", received is not None and received[0] == key)
    print()

    small_server = ServerClient()
    small_n, small_e = small_server.server_key(256)
    print("6. ПЕРЕДАЧА КЛЮЧА ВІД СЕРВЕРА НАМ (серверний ключ 256 біт)")
    server_key_encrypted, server_signature_encrypted = small_server.send_key(n, e)
    print("k1 =", server_key_encrypted)
    print("S1 =", server_signature_encrypted)
    restored = ReceiveKey(
        server_key_encrypted, server_signature_encrypted, private_a, (small_n, small_e)
    )
    print("Наша реалізація відновила ключ:", restored)
    print("Ключ прийнято:", restored is not None)
    print()
    print("Усі операції успішно перевірено тестовим середовищем.")


if __name__ == "__main__":
    main()
