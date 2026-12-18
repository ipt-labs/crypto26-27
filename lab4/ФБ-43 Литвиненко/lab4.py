import random
bit = 256
r = 40
small = [2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43, 47]

# ==========================================
# Пункт 1. Генерація простих чисел
# ==========================================

#Схема Горнера (швидке піднесення числа до степеня)
def Gorner(x, a, m):
    y = 1
    for i in bin(a)[2:]:
        y = y**2 % m
        if i == "1":
            y = (y * x) % m
    return y


#Алгоритм Евкліда
def GCD(a, b):
    while b != 0:
        a, b = b, a % b
    return a


#Тест пробних ділень
def test(p):
    if p < 2:
        return False
    for i in small:
        if p == i:
            return True
        if p % i == 0:
            return False
    return True


#Тест Міллера-Рабіна
def miller(p, r, debug=False):
    if r < 1:
        raise ValueError("Кількість раундів має бути додатною")
    if p < 2:
        return False
    if p in small:
        return True
    if p % 2 == 0:
        return False

    d = p - 1
    s = 0 
    while d % 2 == 0:
        d //= 2
        s += 1
    if debug:
        print("p =", p)
        print("p - 1 =", p - 1)
        print("d =", d)
        print("s =", s)
        print("p - 1 == d * 2**s:", p - 1 == d * 2**s)

    for i in range(r):
        a = random.randint(2, p-2)
        gcd = GCD(a, p)
        if debug and i == 0:
            print("Основа a =", a)
            print("GCD(a, p) =", gcd)
        if gcd != 1:
            return False
        x = Gorner(a, d, p)   #x = a^d mod p
        if debug and i == 0:
            print("x_0 = a^d mod p =", x)
        if x == 1 or x == p - 1:
            if debug and i == 0:
                print("Раунд пройдено: x_0 == 1 або p - 1")
            continue
        
        for j in range(1, s):
            x = x**2 % p
            if debug and i == 0:
                print(f"j = {j}, x_{j} = {x}")
            if x == p - 1:
                if debug and i == 0:
                    print("Раунд пройдено: x_j == p - 1")
                break
            if x == 1:
                return False
        else:
            return False
        
    return True


# Генерація випадкового простого числа
def generate(bits, rounds=r):
    if bits < 2:
        raise ValueError("Довжина має бути не менша 2 біт")
    while True:
        p = random.getrandbits(bits)
        # Встановлюємо старший біт в 1
        p |= 1 << (bits - 1)
        # Встановлюємо молодший біт в 1
        p |= 1

        # Тест пробних ділень
        if not test(p):
            print(f"Кандидат: {p}")
            print("Не пройшов тест пробних ділень")
            continue

        # Тест Міллера-Рабіна
        if not miller(p, rounds):
            print(f"Кандидат: {p}")
            print("Не пройшов тест Міллера-Рабіна")
            continue
        return p


"""
2. За допомогою цієї функції згенерувати дві пари простих чисел p, q і p₁, q₁ довжини
щонайменше 256 біт. При цьому пари чисел беруться так, щоб pq ≤ p₁q₁; p і q - прості
числа для побудови ключів абонента А, p₁ і q₁ - абонента B.
"""
def generate_2(bits):

    p = generate(bits)
    q = generate(bits)
    p1 = generate(bits)
    q1 = generate(bits)

    n1 = p * q
    n2 = p1 * q1
    # Перевірка умови pq <= p1q1
    if n1 > n2:
        p, q, p1, q1 = p1, q1, p, q

    return p, q, p1, q1



# ==========================================
# Пункт 3. Генерація ключових пар RSA
# ==========================================

# Розширений алгоритм Евкліда
def ExtendedGCD(a, b):
    if b == 0:
        return a, 1, 0
    gcd, x1, y1 = ExtendedGCD(b, a % b)
    x = y1
    y = x1 - (a // b) * y1
    return gcd, x, y


# Знаходження оберненого елемента
def ModInverse(e, phi):
    gcd, x, y = ExtendedGCD(e, phi)
    if gcd != 1:
        raise ValueError("Обернений елемент не існує")
    return x % phi


# Генерація ключової пари RSA
def GenerateKeyPair(p, q):
    if p == q:
        raise ValueError("Числа p та q повинні бути різними")

    n = p * q
    phi = (p - 1) * (q - 1)
    # Вибір відкритої експоненти
    e = 65537 #2^16 + 1

    if e >= phi or GCD(e, phi) != 1:
        while True:
            e = random.randint(2, phi - 1)
            if GCD(e, phi) == 1:
                break

    # Обчислення секретної експоненти
    d = ModInverse(e, phi)

    # Формування ключів
    public_key = (n, e)
    private_key = (d, p, q)
    return public_key, private_key


# ==========================================
# Генерація ключів для абонентів А та B
# ==========================================

p, q, p1, q1 = generate_2(bit)

# Перевірка унікальності простих чисел
while len({p, q, p1, q1}) != 4:
    p, q, p1, q1 = generate_2(bit)

print("\n========== ПУНКТ 1. Проміжні результати Міллера-Рабіна ==========")
print("Результат одного додаткового раунду:", miller(p, 1, debug=True))

print("\n========== ПУНКТ 2. Дві пари простих чисел ==========")
print("p =", p)
print("q =", q)
print("p1 =", p1)
print("q1 =", q1)
print("pq <= p1q1:", p * q <= p1 * q1)
print("Усі числа різні:", len({p, q, p1, q1}) == 4)

print("\n========== ПУНКТ 3 ==========")
# Ключі абонента А
public_A, private_A = GenerateKeyPair(p, q)

# Ключі абонента B
public_B, private_B = GenerateKeyPair(p1, q1)

print("\nАбонент А:")
print("Відкритий ключ (n, e):", public_A)
print("Секретний ключ (d, p, q):", private_A)

print("\nАбонент B:")
print("Відкритий ключ (n1, e1):", public_B)
print("Секретний ключ (d1, p1, q1):", private_B)


# ==========================================
# Перевірка параметрів RSA абонента А
# ==========================================

n, e = public_A
d, p, q = private_A

n1, e1 = public_B
d1, p1, q1 = private_B

phi = (p - 1) * (q - 1)

print("\nОсновні параметри RSA абонента А:")

print("p =", p)
print("q =", q)
print("n =", n)
print("phi =", phi)
print("e =", e)
print("d =", d)

print("\nПеревірка співвідношень:")

print("p != q:", p != q)
print("n = p * q:", n == p * q)
print("phi = n - p - q + 1:", phi == n - p - q + 1)
print("p пройшло повторний тест:", test(p) and miller(p, r))
print("q пройшло повторний тест:", test(q) and miller(q, r))
print("2 <= e < phi:", 2 <= e < phi)
print("GCD(e, phi) = 1:", GCD(e, phi) == 1)
print("0 < d < phi:", 0 < d < phi)
print("(e * d) % phi = 1:", (e * d) % phi == 1)

print("\nПеревірка бітової довжини простих чисел:")
print("p:", p.bit_length())
print("q:", q.bit_length())
print("p1:", p1.bit_length())
print("q1:", q1.bit_length())

print("\nПеревірка модулів абонентів:")
print("n <= n1:", n <= n1)


# ==========================================
# Пункт 4. Шифрування, розшифрування
# та цифровий підпис RSA
# ==========================================

# Шифрування повідомлення
def Encrypt(M, public_key):
    n, e = public_key

    if not 0 <= M < n:
        raise ValueError("Повідомлення виходить за межі модуля")
    C = Gorner(M, e, n)

    return C


# Розшифрування повідомлення
def Decrypt(C, private_key):
    d, p, q = private_key
    n = p * q

    if not 0 <= C < n:
        raise ValueError("Некоректна криптограма")
    M = Gorner(C, d, n)
    return M


# Створення цифрового підпису
def Sign(M, private_key):
    d, p, q = private_key
    n = p * q
    if not 0 <= M < n:
        raise ValueError("Некоректне повідомлення")
    S = Gorner(M, d, n)

    return S


# Перевірка цифрового підпису
def Verify(M, S, public_key):
    n, e = public_key
    if not (0 <= M < n and 0 <= S < n):
        return False
    M_check = Gorner(S, e, n)

    return M == M_check


# ==========================================
# Перевірка шифрування та підпису для абонентів А та B
# ==========================================

print("\n========== ПУНКТ 4 ==========")

# Генерація випадкового повідомлення
M = random.randint(1, min(n, n1) - 1)
print("\nВипадкове повідомлення M =", M)


# Абонент А
print("\n----- Абонент А -----")

C_A = Encrypt(M, public_A)
M_A = Decrypt(C_A, private_A)

S_A = Sign(M, private_A)
V_A = Verify(M, S_A, public_A)

print("Відкрите повідомлення:", M)
print("Криптограма:", C_A)
print("Розшифроване повідомлення:", M_A)
print("Правильність розшифрування:", M == M_A)

print("Цифровий підпис:", S_A)
print("Перевірка підпису:", V_A)
print("Змінене повідомлення відхилено:", not Verify((M + 1) % n, S_A, public_A))


# Абонент B
print("\n----- Абонент B -----")

C_B = Encrypt(M, public_B)
M_B = Decrypt(C_B, private_B)

S_B = Sign(M, private_B)
V_B = Verify(M, S_B, public_B)

print("Відкрите повідомлення:", M)
print("Криптограма:", C_B)
print("Розшифроване повідомлення:", M_B)
print("Правильність розшифрування:", M == M_B)

print("Цифровий підпис:", S_B)
print("Перевірка підпису:", V_B)
print("Змінене повідомлення відхилено:", not Verify((M + 1) % n1, S_B, public_B))


# ==========================================
# Пункт 5. Протокол конфіденційного
# розсилання ключів
# ==========================================

# Відправлення ключа від А до B
def SendKey(k, private_sender, public_receiver):

    d, p, q = private_sender
    n_sender = p * q
    n_receiver, e_receiver = public_receiver

    # Перевірка умов протоколу
    if n_sender > n_receiver:
        raise ValueError("Не виконується умова n <= n1")

    if not 0 < k < n_sender:
        raise ValueError("Некоректне значення ключа k")

    # Підписуємо ключ секретним ключем А
    S = Sign(k, private_sender)

    # Шифруємо ключ відкритим ключем B
    k1 = Encrypt(k, public_receiver)

    # Шифруємо підпис відкритим ключем B
    S1 = Encrypt(S, public_receiver)

    print("\n----- Дії відправника А -----")

    print("Початковий ключ k =", k)
    print("Цифровий підпис S =", S)
    print("Зашифрований ключ k1 =", k1)
    print("Зашифрований підпис S1 =", S1)

    return k1, S1


# Отримання ключа абонентом B
def ReceiveKey(k1, S1, private_receiver, public_sender):

    n_sender, e_sender = public_sender
    _, p_receiver, q_receiver = private_receiver
    n_receiver = p_receiver * q_receiver
    if n_sender > n_receiver or not (0 <= k1 < n_receiver and 0 <= S1 < n_receiver):
        return None

    # Розшифрування секретним ключем B
    k = Decrypt(k1, private_receiver)
    S = Decrypt(S1, private_receiver)

    # Перевірка підпису відкритим ключем А
    valid = 0 < k < n_sender and Verify(k, S, public_sender)
    print("\n----- Дії отримувача B -----")
    print("Розшифрований ключ k =", k)
    print("Розшифрований підпис S =", S)
    print("Перевірка справжності:", valid)

    if valid:
        return k

    return None


# ==========================================
# Перевірка роботи протоколу передачі ключа
# ==========================================

print("\n========== ПУНКТ 5 ==========")

# Генерація випадкового секретного ключа
k = random.randint(1, n - 1)

# Абонент А формує повідомлення
k1, S1 = SendKey(k, private_A, public_B)

# Передавання відкритим каналом
print("\n----- Відкритий канал зв'язку -----")
print("Передається k1 =", k1)
print("Передається S1 =", S1)

# Абонент B отримує повідомлення
received_k = ReceiveKey(
    k1, S1, private_B, public_A
)

print("\n----- Результат протоколу -----")
print("Початковий ключ:", k)
print("Отриманий ключ:", received_k)
print("Ключ передано правильно:", k == received_k)
print("\nКонфіденційність забезпечується")
print("відкритим і секретним ключами абонента B.")
print("\nСправжність відправника підтверджується")
print("секретним і відкритим ключами абонента А.")