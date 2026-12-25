"""A 289X belső önellentmondásai és a .pb tartalma. Csak olvas."""

import collections
import hashlib
import json
import zlib

R = '/Volumes/_ARCHIVE/(14.) Unified Normative Intelligence and Cognitive Analytics for Global Development/'
Q = R + '09_UNICAGD_289X/ORIGINAL_ARTIFACTS/UNICAGD_289X'
j = open(Q + '.json', 'rb').read()
p = open(Q + '.proto', 'rb').read()
b = open(Q + '.pb', 'rb').read()
d = json.loads(j)
print('proto sha a pb-ben:', b.find(hashlib.sha256(p).digest()))


def ks(mode, key, n):
    o = b''
    i = 0
    h = key
    while len(o) < n:
        if mode == 'ctr8':
            o += hashlib.sha256(key + i.to_bytes(8, 'big')).digest()
        if mode == 'ctr4':
            o += hashlib.sha256(key + i.to_bytes(4, 'big')).digest()
        if mode == 'ctr8l':
            o += hashlib.sha256(key + i.to_bytes(8, 'little')).digest()
        if mode == 'ctrs':
            o += hashlib.sha256(key + str(i).encode()).digest()
        if mode == 'rep':
            o += key
        if mode == 'chain':
            h = hashlib.sha256(h).digest()
            o += h
        if mode == 'chain0':
            o += h
            h = hashlib.sha256(h).digest()
        i += 1
    return o


keys = {'sha(json+proto)': hashlib.sha256(j + p).digest(), 'hex': hashlib.sha256(j + p).hexdigest().encode()}
ok = False
for off in range(20, 180):
    for kn, k in keys.items():
        for m in ('ctr8', 'ctr4', 'ctr8l', 'ctrs', 'rep', 'chain', 'chain0'):
            s = ks(m, k, 64)
            x = bytes(a ^ c for a, c in zip(b[off : off + 8], s, strict=False))
            if x[:1] == b'\x78' and x[1:2] in b'\x01\x9c\xda\x5e':
                full = bytes(a ^ c for a, c in zip(b[off:], ks(m, k, len(b) - off), strict=False))
                try:
                    t = zlib.decompress(full)
                    print('PB kibontva: eltolás', off, kn, m, len(t), 'azonos a JSON-nal:', t == j, t[:60])
                    ok = True
                except Exception:
                    pass
print('kibontva' if ok else 'pb: a leírt eljárás egyszerű változataival nem bontható ki')
E_ = d['COMPACTIBILITY_ENVELOPES']
print('önfelügyelet:', E_['LEADERSHIP_INTEL_META']['spec']['governance_awareness']['delegation'])
a = json.load(open('02_kutatas/lineage.json'))
x, y = a['UWICAGD2 2.1.2']['priors'], a['266X']['priors']
print('eltérő priorok', {k: (x.get(k), y.get(k)) for k in set(x) | set(y) if x.get(k) != y.get(k)})
print(sum(x.values()), sum(y.values()))


def walk(z, path=''):
    if isinstance(z, dict):
        if 'prior' in z:
            yield path, z
        for k, v in z.items():
            yield from walk(v, path + '/' + k)
    elif isinstance(z, list):
        for v in z:
            yield from walk(v, path + '[]')


for f in ('00_UWICAGD_SYNTHESIS_BRIDGE/ORIGINAL_ARTIFACTS/UWICAGD2_v2.1.2_FULL_ABSOLUTE.json', '08_UNICAGD_266X/ORIGINAL_ARTIFACTS/UNICAGD_266X.json'):
    g = json.load(open(R + f))
    c = collections.defaultdict(list)
    for pa, z in walk(g):
        c[pa].append(z['prior'])
    print(f[-30:], {k[-60:]: (len(v), round(sum(v), 6)) for k, v in c.items()})
