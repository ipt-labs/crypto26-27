from dataclasses import dataclass, asdict
from math import gcd
import secrets
import json
from pathlib import Path


def mod_pow(x, exponent, modulus):
    if modulus <= 0 or exponent < 0:
        raise ValueError('Invalid modulus or exponent')
    y = 1 % modulus
    for bit in bin(exponent)[2:]:
        y = y * y % modulus
        if bit == '1':
            y = y * x % modulus
    return y


def small_primes(limit=1000):
    primes = []
    for i in range(2, limit + 1):
        if all(i % p for p in primes if p*p <= i):
            primes.append(i)
    return primes


SMALL_PRIMES = small_primes()


def decompose(n):
    d, s = n - 1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    return d, s


def miller_round(n, a):
    d, s = decompose(n)
    x = mod_pow(a, d, n)
    residues = [x]
    passed = x in (1, n - 1)
    if not passed:
        for _ in range(1, s):
            x = x*x % n
            residues.append(x)
            if x == n - 1:
                passed = True
                break
            if x == 1:
                break
    return passed, {'a': a, 'd': d, 's': s, 'residues': residues, 'passed': passed}


def primality(n, rounds=40):
    if rounds < 1:
        raise ValueError('rounds must be positive')
    if n < 2:
        return False, 'n < 2', None
    for p in SMALL_PRIMES:
        if n == p:
            return True, 'small prime', None
        if n % p == 0:
            return False, f'trial divisor {p}', None
    first = None
    for _ in range(rounds):
        a = 2 + secrets.randbelow(n - 3)
        passed, trace = miller_round(n, a)
        if first is None:
            first = trace
        if not passed:
            return False, f'Miller-Rabin witness {a}', trace
    return True, f'Miller-Rabin: {rounds} rounds passed', first


def GeneratePrime(bits=256, exclude=()):
    if bits < 16:
        raise ValueError('bits must be >= 16')
    candidates = []
    while True:
        n = secrets.randbits(bits) | (1 << (bits - 1)) | 1
        if n in exclude:
            candidates.append({'candidate': n, 'reason': 'duplicate', 'accepted': False})
            continue
        ok, reason, trace = primality(n)
        candidates.append({'candidate': n, 'reason': reason, 'accepted': ok})
        if ok:
            return n, candidates, trace


def inverse(a, m):
    r0, r1, t0, t1 = m, a, 0, 1
    while r1:
        q = r0 // r1
        r0, r1 = r1, r0 - q*r1
        t0, t1 = t1, t0 - q*t1
    if r0 != 1:
        raise ValueError('No inverse')
    return t0 % m


@dataclass(frozen=True)
class PublicKey:
    n: int
    e: int


@dataclass(frozen=True)
class PrivateKey:
    d: int
    p: int
    q: int

    @property
    def n(self):
        return self.p * self.q


def GenerateKeyPair(p, q):
    if p == q or p < 3 or q < 3 or not primality(p)[0] or not primality(q)[0]:
        raise ValueError('Distinct odd primes required')
    n, phi = p*q, (p-1)*(q-1)
    e = 65537
    if not (2 <= e < phi and gcd(e, phi) == 1):
        while True:
            e = 2 + secrets.randbelow(phi - 2)
            if gcd(e, phi) == 1:
                break
    d = inverse(e, phi)
    return PublicKey(n, e), PrivateKey(d, p, q)


def _check_value(x, n):
    if not isinstance(x, int) or not 0 <= x < n:
        raise ValueError('Value must satisfy 0 <= x < modulus')


def Encrypt(M, public):
    _check_value(M, public.n)
    return mod_pow(M, public.e, public.n)


def Decrypt(C, private):
    _check_value(C, private.n)
    return mod_pow(C, private.d, private.n)


def Sign(M, private):
    _check_value(M, private.n)
    return mod_pow(M, private.d, private.n)


def Verify(M, S, public):
    if not (0 <= M < public.n and 0 <= S < public.n):
        return False
    return mod_pow(S, public.e, public.n) == M


def SendKey(k, sender_private, receiver_public):
    if not 0 < k < sender_private.n or sender_private.n > receiver_public.n:
        raise ValueError('Require 0 < k < n_sender <= n_receiver')
    S = Sign(k, sender_private)
    return Encrypt(k, receiver_public), Encrypt(S, receiver_public)


def ReceiveKey(k1, S1, receiver_private, sender_public):
    if sender_public.n > receiver_private.n:
        raise ValueError('Require n_sender <= n_receiver')
    k, S = Decrypt(k1, receiver_private), Decrypt(S1, receiver_private)
    if not 0 < k < sender_public.n or not Verify(k, S, sender_public):
        raise ValueError('Invalid key or signature')
    return k


def experiment(bits=256):
    generated = []
    for _ in range(4):
        generated.append(GeneratePrime(bits, [g[0] for g in generated]))
    pairs = [generated[:2], generated[2:]]
    pairs.sort(key=lambda pair: pair[0][0]*pair[1][0])
    result = {'bits': bits, 'rounds': 40, 'participants': {}}
    keys = {}
    for name, pair, labels in zip(('A', 'B'), pairs, (('p', 'q'), ('p1', 'q1'))):
        p, q = (g[0] for g in pair)
        pub, priv = GenerateKeyPair(p, q)
        keys[name] = pub, priv
        phi = (p-1)*(q-1)
        result['participants'][name] = {
            'prime_generation': {label: {'value': g[0], 'candidates': g[1], 'trace': g[2]} for label, g in zip(labels, pair)},
            'public': asdict(pub), 'private': asdict(priv), 'phi': phi,
            'checks': {'p_bits': p.bit_length(), 'q_bits': q.bit_length(), 'distinct': p != q,
                       'n_bits': pub.n.bit_length(), 'gcd_e_phi': gcd(pub.e, phi),
                       'e_in_range': 2 <= pub.e < phi, 'ed_mod_phi': pub.e*priv.d % phi}}
    A, a = keys['A']; B, b = keys['B']
    M = 1 + secrets.randbelow(A.n - 1)
    for name, (pub, priv) in keys.items():
        C, S = Encrypt(M, pub), Sign(M, priv)
        recovered = Decrypt(C, priv)
        result['participants'][name]['example'] = {'M': M, 'C': C, 'decrypted': recovered, 'S': S,
            'verified': Verify(M, S, pub), 'signature_power': mod_pow(S, pub.e, pub.n),
            'modified_message_rejected': not Verify((M+1) % pub.n, S, pub)}
        assert recovered == M and Verify(M, S, pub)
    k = 1 + secrets.randbelow(A.n-1)
    k1, S1 = SendKey(k, a, B)
    got = ReceiveKey(k1, S1, b, A)
    S = Sign(k, a)
    result['protocol'] = {'k': k, 'S': S, 'k1': k1, 'S1': S1,
        'received_k': got, 'received_S': Decrypt(S1, b), 'signature_power': mod_pow(S, A.e, A.n),
        'verified': got == k, 'modulus_order': A.n <= B.n}
    assert got == k and result['protocol']['received_S'] == S
    return result


if __name__ == '__main__':
    data = experiment()
    out = Path(__file__).resolve().parent / 'results.json'
    out.write_text(json.dumps(data, indent=2), encoding='utf-8')
    for name, participant in data['participants'].items():
        print(name, participant['checks'])
        for label, gen in participant['prime_generation'].items():
            print(label, '=', gen['value'], '| rejected:', len(gen['candidates'])-1)
        print('Encryption/decryption:', participant['example']['M'] == participant['example']['decrypted'])
        print('Signature:', participant['example']['verified'])
    print('Protocol:', data['protocol']['verified'])
    print('Full numerical results:', out.name)
