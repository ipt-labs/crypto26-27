"""Lab 4: textbook RSA, primality testing and authenticated key transport.
Educational keys only. No padding; not suitable for real-world cryptography.
Run without arguments to generate the experiment and save its results.
"""
from pathlib import Path
from math import gcd
import argparse
import json
import secrets

BASE = Path(__file__).resolve().parent
SMALL_PRIMES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31, 37, 41, 43,
                47, 53, 59, 61, 67, 71, 73, 79, 83, 89, 97)
ROUNDS = 32
BITS = 256


def mod_power(x, exponent, modulus):
    """Binary exponentiation, reducing after every multiplication."""
    if modulus <= 0 or exponent < 0:
        raise ValueError('Invalid modulus or exponent')
    result = 1 % modulus
    x %= modulus
    for bit in bin(exponent)[2:]:
        result = result * result % modulus
        if bit == '1':
            result = result * x % modulus
    return result


def egcd(a, b):
    r0, r1, u0, u1, v0, v1 = a, b, 1, 0, 0, 1
    while r1:
        q = r0 // r1
        r0, r1 = r1, r0-q*r1
        u0, u1 = u1, u0-q*u1
        v0, v1 = v1, v0-q*v1
    return r0, u0, v0


def inverse(a, n):
    g, u, _ = egcd(a % n, n)
    if g != 1:
        raise ValueError('No inverse')
    return u % n


def miller_round(n, a):
    """One Miller-Rabin round with all intermediate residues."""
    d, s = n-1, 0
    while d % 2 == 0:
        d //= 2
        s += 1
    g = gcd(a, n)
    trace = {'n': n, 'base': a, 'd': d, 's': s, 'gcd': g, 'residues': []}
    if g != 1:
        trace.update(passed=False, reason='nontrivial gcd')
        return False, trace
    x = mod_power(a, d, n)
    trace['residues'].append(x)
    if x in (1, n-1):
        trace.update(passed=True, reason='initial residue is 1 or n-1')
        return True, trace
    for _ in range(1, s):
        x = x*x % n
        trace['residues'].append(x)
        if x == n-1:
            trace.update(passed=True, reason='squared residue is n-1')
            return True, trace
        if x == 1:
            break
    trace.update(passed=False, reason='Miller-Rabin witness')
    return False, trace


def primality(n, rounds=ROUNDS):
    """Trial division followed by independently sampled MR bases."""
    if rounds < 1:
        raise ValueError('At least one round is required')
    if n < 2:
        return False, {'reason': 'n < 2'}
    for p in SMALL_PRIMES:
        if n == p:
            return True, {'reason': 'small prime'}
        if n % p == 0:
            return False, {'reason': 'trial division', 'divisor': p}
    first = None
    for i in range(rounds):
        a = secrets.randbelow(n-3)+2  # [2, n-2]
        passed, trace = miller_round(n, a)
        if i == 0:
            first = trace
        if not passed:
            return False, {'reason': 'Miller-Rabin witness', 'round': i+1, 'trace': trace}
    return True, {'reason': 'passed Miller-Rabin', 'rounds': rounds, 'first_round': first}


def generate_prime(bits=BITS):
    """Choose random odd starting points and test successive odd numbers."""
    if bits < 8:
        raise ValueError('At least 8 bits required')
    rejected = []
    while True:
        candidate = secrets.randbits(bits) | (1 << (bits-1)) | 1
        while candidate.bit_length() == bits:
            passed, info = primality(candidate)
            if passed:
                return candidate, {'prime': candidate, 'bits': bits,
                                   'rejected': rejected, 'accepted': info}
            rejected.append({'candidate': candidate, **info})
            candidate += 2


def GenerateKeyPair(bits=BITS):
    """Return public (n,e), private (d,p,q) and experiment parameters."""
    e = 65537
    logs = []
    while True:
        p, lp = generate_prime(bits)
        q, lq = generate_prime(bits)
        logs.append({'p': lp, 'q': lq})
        phi = (p-1)*(q-1)
        if p != q and gcd(e, phi) == 1:
            break
    n = p*q
    d = inverse(e, phi)
    return {'public': (n,e), 'private': (d,p,q), 'phi': phi,
            'generation': logs}


def _check(value, n):
    if not 0 <= value < n:
        raise ValueError('Value must be in [0,n)')


def Encrypt(message, public_key):
    n, e = public_key
    _check(message, n)
    return mod_power(message, e, n)


def Decrypt(ciphertext, private_key):
    n, d = private_key
    _check(ciphertext, n)
    return mod_power(ciphertext, d, n)


def Sign(message, private_key):
    n, d = private_key
    _check(message, n)
    return mod_power(message, d, n)


def Verify(message, signature, public_key):
    n, e = public_key
    if not (0 <= message < n and 0 <= signature < n):
        return False
    return mod_power(signature, e, n) == message


def SendKey(k, sender_private, receiver_public):
    n, d = sender_private
    n1, e1 = receiver_public
    if n1 < n or not 0 < k < n:
        raise ValueError('Require n_receiver >= n_sender and 0 < k < n_sender')
    s = Sign(k, sender_private)
    return Encrypt(k, receiver_public), Encrypt(s, receiver_public)


def ReceiveKey(packet, receiver_private, sender_public):
    n1, d1 = receiver_private
    n, e = sender_public
    if n1 < n:
        raise ValueError('Receiver modulus is too small')
    k1, s1 = packet
    k = Decrypt(k1, receiver_private)
    s = Decrypt(s1, receiver_private)
    if not 0 < k < n or not Verify(k, s, sender_public):
        raise ValueError('Invalid key or signature')
    return k, s


def private_operation_key(pair):
    return pair['public'][0], pair['private'][0]


def self_test():
    for n in (2,3,5,97,101,257):
        assert primality(n)[0]
    for n in (0,1,4,9,341,561,1105,1729,10403):
        assert not primality(n)[0]
    assert not miller_round(561, 2)[0]
    assert miller_round(2047, 2)[0]  # strong pseudoprime to base 2
    assert not miller_round(2047, 3)[0]
    for x in range(9):
        for e in range(10):
            assert mod_power(x,e,13) == pow(x,e,13)
    assert inverse(17,3120) == 2753
    public, private = (3233,17), (3233,2753)
    for m in (0,1,42,61,53,3232):
        assert Decrypt(Encrypt(m,public),private) == m
        s = Sign(m,private)
        assert Verify(m,s,public)
        assert not Verify((m+1)%3233,s,public)


def run_experiment():
    self_test()
    A, B = sorted((GenerateKeyPair(), GenerateKeyPair()), key=lambda pair: pair['public'][0])
    # Extremely unlikely duplicate primes/moduli; regenerate until distinct.
    while len(set(A['private'][1:]+B['private'][1:])) != 4:
        A, B = sorted((GenerateKeyPair(), GenerateKeyPair()), key=lambda pair: pair['public'][0])
    lines = ['Lab 4 / group FB-43 / variant 18 (common RSA task)',
             'Educational textbook RSA; generated keys are public experiment data.',
             'Arithmetic and RSA self-tests: passed',
             f'Prime size: {BITS} bits; Miller-Rabin rounds: {ROUNDS}',
             f'Trial divisors: {SMALL_PRIMES}', 'All integers below are decimal unless labelled HEX.']
    examples = {}
    for label, pair in [('A', A), ('B', B)]:
        n,e = pair['public']; d,p,q = pair['private']; phi = pair['phi']
        checks = {'p!=q': p != q, 'p and q bits>=256': min(p.bit_length(),q.bit_length())>=256,
                  'n=p*q': n == p*q, 'phi=(p-1)*(q-1)': phi==(p-1)*(q-1),
                  '1<e<phi': 1<e<phi, 'gcd(e,phi)=1': gcd(e,phi)==1,
                  'e*d mod phi=1': e*d%phi==1, '0<d<phi': 0<d<phi}
        assert all(checks.values())
        lines += ['', f'=== Subscriber {label} ===', f'p = {p}', f'q = {q}', f'n = {n}',
                  f'phi = {phi}', f'e = {e}', f'd = {d}', f'n bits = {n.bit_length()}',
                  f'e*d mod phi = {e*d%phi}', f'gcd(e,phi) = {gcd(e,phi)}']
        lines += [f'{name}: {value}' for name,value in checks.items()]
        for i, generation in enumerate(pair['generation'],1):
            for prime_label, log in generation.items():
                lines.append(f'Generation {i}, {prime_label}: rejected candidates = {len(log["rejected"])}')
                for fail in log['rejected']:
                    reason = (f'divisor {fail["divisor"]}' if 'divisor' in fail else
                              f'MR witness {fail["trace"]["base"]}')
                    lines.append(f'  {fail["candidate"]} : {reason}')
        private = private_operation_key(pair)
        m = secrets.randbelow(n-1)+1
        c = Encrypt(m,pair['public']); recovered = Decrypt(c,private)
        s = Sign(m,private); valid = Verify(m,s,pair['public'])
        bad = Verify((m+1)%n,s,pair['public'])
        assert recovered == m and valid and not bad
        examples[label] = {'M': m, 'C': c, 'recovered_M': recovered, 'S': s,
                           'verified': valid, 'tampered_message_verified': bad}
        lines += [f'{name} = {value}' for name,value in examples[label].items()]
    trace = A['generation'][-1]['p']['accepted']['first_round']
    lines += ['', '=== Miller-Rabin trace for A.p ===', f'p = {trace["n"]}',
              f'base = {trace["base"]}', f'd = {trace["d"]}', f's = {trace["s"]}',
              f'gcd(base,p) = {trace["gcd"]}']
    lines += [f'x_{i} = {v}' for i,v in enumerate(trace['residues'])]
    lines += [f'Passed: {trace["passed"]}; {trace["reason"]}']
    assert A['public'][0] <= B['public'][0]
    k = secrets.randbelow(A['public'][0]-1)+1
    s = Sign(k,private_operation_key(A))
    packet = SendKey(k,private_operation_key(A),B['public'])
    kr,sr = ReceiveKey(packet,private_operation_key(B),A['public'])
    assert (kr,sr) == (k,s)
    try:
        ReceiveKey((packet[0],0),private_operation_key(B),A['public'])
    except ValueError:
        tamper_rejected = True
    else:
        tamper_rejected = False
    assert tamper_rejected
    transfer = {'k': k, 'S': s, 'k1': packet[0], 'S1': packet[1],
                'received_k': kr, 'received_S': sr, 'verified': True,
                'tampered_packet_rejected': tamper_rejected}
    lines += ['', '=== Key transport A -> B ===', 'n_A <= n_B: True']
    lines += [f'{name} = {value}' for name,value in transfer.items()]
    lines += ['Confidentiality: receiver B public key encrypts k and S; B private key decrypts.',
              'Authentication: sender A private key signs k; A public key verifies.',
              'Local tests: PASSED. External web service is a separate manual check.']
    data = {'A': A, 'B': B, 'examples': examples, 'miller_rabin_trace': trace,
            'transfer': transfer, 'bits': BITS, 'rounds': ROUNDS}
    (BASE/'results.json').write_text(json.dumps(data,indent=2)+'\n',encoding='utf-8')
    (BASE/'results.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    for label,pair in [('A',A),('B',B)]:
        print(f'{label}: p,q = {BITS} bits; n = {pair["public"][0].bit_length()} bits')
        print(f'  encrypt/decrypt: OK; sign/verify: OK; altered message: rejected')
    print(f'Key transport: OK; altered packet: rejected; n_A <= n_B: True')
    print('Saved results.json and results.txt. Educational keys only.')


def integer(value):
    return int(value,16) if value.lower().startswith('0x') else int(value,10)


def show_integer(value):
    print('DEC:',value)
    print('HEX:',format(value,'x'))


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation',nargs='?',default='demo',choices=['demo','keys','encrypt','decrypt','sign','verify','send','receive'])
    parser.add_argument('values',nargs='*',help='Integers in decimal or 0x-prefixed hex')
    args = parser.parse_args()
    if args.operation == 'demo':
        if args.values: parser.error('demo needs no values')
        run_experiment(); return
    if args.operation == 'keys':
        if args.values: parser.error('keys needs no values')
        data = json.loads((BASE/'results.json').read_text(encoding='utf-8'))
        for label in ('A','B'):
            n,e = data[label]['public']; d,p,q = data[label]['private']
            print(f'{label} (educational):')
            for name,value in [('n',n),('e',e),('d',d),('p',p),('q',q)]:
                print(name); show_integer(value)
        return
    required = {'encrypt':3,'decrypt':3,'sign':3,'verify':4,'send':5,'receive':6}
    if len(args.values)!=required[args.operation]:
        parser.error('Usage: encrypt M n e | decrypt C n d | sign M n d | verify M S n e | send k nA dA nB eB | receive k1 S1 nB dB nA eA')
    v = list(map(integer,args.values))
    if args.operation == 'encrypt': show_integer(Encrypt(v[0],tuple(v[1:])))
    elif args.operation == 'decrypt': show_integer(Decrypt(v[0],tuple(v[1:])))
    elif args.operation == 'sign': show_integer(Sign(v[0],tuple(v[1:])))
    elif args.operation == 'verify': print(Verify(v[0],v[1],tuple(v[2:])))
    elif args.operation == 'send':
        k1,s1 = SendKey(v[0],tuple(v[1:3]),tuple(v[3:5]))
        print('k1:'); show_integer(k1); print('S1:'); show_integer(s1)
    else:
        k,s = ReceiveKey(tuple(v[:2]),tuple(v[2:4]),tuple(v[4:6]))
        print('k:'); show_integer(k); print('S:'); show_integer(s)


if __name__ == '__main__':
    cli()
