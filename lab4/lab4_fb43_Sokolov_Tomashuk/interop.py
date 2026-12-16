import argparse
import json
from pathlib import Path
from rsa_lab import PublicKey, PrivateKey, Encrypt, Decrypt, Sign, Verify, SendKey, ReceiveKey


def number(s):
    return int(s, 16) if s.lower().startswith('0x') else int(s, 10)


def show(name, x):
    if isinstance(x, bool):
        print(f'{name}: {x}')
    else:
        print(f'{name} (decimal): {x}\n{name} (hex): {x:X}')


p = argparse.ArgumentParser(description=__doc__)
p.add_argument('operation', choices=['public', 'encrypt', 'decrypt', 'sign', 'verify', 'send', 'receive'])
p.add_argument('--user', choices=['A', 'B'], default='A')
for name in ['n', 'e', 'm', 'c', 's', 'k', 'k1', 's1']:
    p.add_argument('--'+name, type=number)
a = p.parse_args()
data = json.loads(Path(__file__).with_name('results.json').read_text())['participants'][a.user]
pub, priv = PublicKey(**data['public']), PrivateKey(**data['private'])
required = {'public': [], 'encrypt': ['m','n','e'], 'decrypt': ['c'], 'sign': ['m'],
            'verify': ['m','s','n','e'], 'send': ['k','n','e'], 'receive': ['k1','s1','n','e']}
for field in required[a.operation]:
    if getattr(a, field) is None:
        p.error('--'+field+' is required')
other = PublicKey(a.n, a.e) if a.n is not None and a.e is not None else None
if a.operation == 'public':
    show('n', pub.n); show('e', pub.e)
elif a.operation == 'encrypt': show('C', Encrypt(a.m, other))
elif a.operation == 'decrypt': show('M', Decrypt(a.c, priv))
elif a.operation == 'sign': show('S', Sign(a.m, priv))
elif a.operation == 'verify': show('Verified', Verify(a.m, a.s, other))
elif a.operation == 'send':
    k1, s1 = SendKey(a.k, priv, other)
    show('k1', k1); show('S1', s1)
else: show('k', ReceiveKey(a.k1, a.s1, priv, other))
