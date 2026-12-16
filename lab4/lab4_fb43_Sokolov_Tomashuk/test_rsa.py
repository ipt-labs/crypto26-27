import json
import unittest
from pathlib import Path
import rsa_lab as r

DATA = json.loads(Path(__file__).with_name('results.json').read_text())


def keys(name):
    p = DATA['participants'][name]
    return r.PublicKey(**p['public']), r.PrivateKey(**p['private'])


class RSATests(unittest.TestCase):
    def test_primes(self):
        for n in [2, 3, 17, 997, 1009, 104729]:
            self.assertTrue(r.primality(n)[0], n)
        for n in [-1, 0, 1, 4, 9, 561, 1105, 1729, 1009*1013]:
            self.assertFalse(r.primality(n)[0], n)

    def test_mod_pow(self):
        for n in [2, 17, 3233, keys('A')[0].n]:
            for x in [0, 1, 5, n-1, n+3]:
                for e in [0, 1, 2, 65537]:
                    self.assertEqual(r.mod_pow(x, e, n), pow(x, e, n))

    def test_known_rsa_example(self):
        pub = r.PublicKey(3233, 17)
        priv = r.PrivateKey(2753, 61, 53)
        self.assertEqual(r.Encrypt(65, pub), 2790)
        self.assertEqual(r.Decrypt(2790, priv), 65)
        self.assertTrue(r.Verify(65, r.Sign(65, priv), pub))

    def test_key_constraints(self):
        primes = []
        for name in ['A', 'B']:
            pub, priv = keys(name)
            phi = (priv.p-1)*(priv.q-1)
            for p in (priv.p, priv.q):
                self.assertGreaterEqual(p.bit_length(), 256)
                self.assertTrue(r.primality(p)[0])
                primes.append(p)
            self.assertEqual(pub.n, priv.n)
            self.assertEqual(r.gcd(pub.e, phi), 1)
            self.assertEqual(pub.e*priv.d % phi, 1)
            self.assertEqual(r.GenerateKeyPair(priv.p, priv.q), (pub, priv))
        self.assertEqual(len(set(primes)), 4)
        self.assertLessEqual(keys('A')[0].n, keys('B')[0].n)

    def test_roundtrip_and_signatures(self):
        for name in ['A', 'B']:
            pub, priv = keys(name)
            for M in [0, 1, 42, priv.p, priv.q, pub.n-1, DATA['participants'][name]['example']['M']]:
                c = r.Encrypt(M, pub)
                s = r.Sign(M, priv)
                self.assertEqual(c, pow(M, pub.e, pub.n))
                self.assertEqual(s, pow(M, priv.d, pub.n))
                self.assertEqual(r.Decrypt(c, priv), M)
                self.assertTrue(r.Verify(M, s, pub))
                self.assertFalse(r.Verify((M+1) % pub.n, s, pub))

    def test_protocol_and_saved_results(self):
        A, a = keys('A'); B, b = keys('B')
        p = DATA['protocol']
        self.assertEqual(r.SendKey(p['k'], a, B), (p['k1'], p['S1']))
        self.assertEqual(r.ReceiveKey(p['k1'], p['S1'], b, A), p['k'])
        for k in [1, 42, A.n-1]:
            k1, S1 = r.SendKey(k, a, B)
            self.assertEqual(r.ReceiveKey(k1, S1, b, A), k)

    def test_tampered_protocol(self):
        A, a = keys('A'); B, b = keys('B')
        k1, S1 = r.SendKey(42, a, B)
        with self.assertRaises(ValueError):
            r.ReceiveKey(r.Encrypt(43, B), S1, b, A)
        with self.assertRaises(ValueError):
            r.ReceiveKey(k1, r.Encrypt(0, B), b, A)
        with self.assertRaises(ValueError):
            r.ReceiveKey(r.Encrypt(0, B), r.Encrypt(0, B), b, A)
        with self.assertRaises(ValueError):
            r.SendKey(42, b, A)  # B has the larger modulus

    def test_invalid_ranges(self):
        A, a = keys('A'); B, b = keys('B')
        for x in [-1, A.n]:
            for f, key in [(r.Encrypt, A), (r.Sign, a), (r.Decrypt, a)]:
                with self.assertRaises(ValueError):
                    f(x, key)
            self.assertFalse(r.Verify(1, x, A))
        for k in [0, A.n]:
            with self.assertRaises(ValueError):
                r.SendKey(k, a, B)


if __name__ == '__main__':
    unittest.main(verbosity=2)
