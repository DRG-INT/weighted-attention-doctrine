"""A 289X csomag és elődei: aritmetika, leszármazás, lenyomatok. Csak olvas; privát kulcsot nem nyit meg."""

import base64
import hashlib
import json
import math
import os
import re

R = '/Volumes/_ARCHIVE/(14.) Unified Normative Intelligence and Cognitive Analytics for Global Development/'
W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load(p):
    s = open(R + p, encoding='utf-8').read()
    try:
        return json.loads(s), False
    except json.JSONDecodeError:
        return json.loads(re.sub(r',(\s*[}\]])', r'\1', s)), True


def walk(x, path=''):
    if isinstance(x, dict):
        yield path, x
        for k, v in x.items():
            yield from walk(v, path + '/' + k)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            yield from walk(v, f'{path}[{i}]')


FILES = {
    'CAGD 3.3': '00_CAGD_CANONICAL_ANCESTOR/ORIGINAL_ARTIFACTS/CAGDv3.3.json',
    'UWICAGD2 2.1.2': '00_UWICAGD_SYNTHESIS_BRIDGE/ORIGINAL_ARTIFACTS/UWICAGD2_v2.1.2_FULL_ABSOLUTE.json',
    '250XHU': '02_UNICAGD_250XHU/ORIGINAL_ARTIFACTS/UNICAGD_250XHU.json',
    '256X': '04_UNICAGD_256X/ORIGINAL_ARTIFACTS/UNICAGD_256X.json',
    '257X': '05_UNICAGD_257X/ORIGINAL_ARTIFACTS/UNICAGD_257X.json',
    '266X': '08_UNICAGD_266X/ORIGINAL_ARTIFACTS/UNICAGD_266X.json',
    '289X': '09_UNICAGD_289X/ORIGINAL_ARTIFACTS/UNICAGD_289X.json',
}
out = {}
for n, p in FILES.items():
    d, fixed = load(p)
    w = {}
    pr = {}
    cat = {}
    tabs = {}
    for path, x in walk(d):

        def g(k, x=x):
            return x.get(k, x.get('hu_' + k))

        if g('id') and g('weight_units') is not None and '/physics/' not in path.lower():
            i = str(g('id')).replace('HU_', '')
            (cat if g('domains') is not None else w)[i] = g('weight_units')
        if g('id') and g('prior') is not None:
            pr[str(g('id')).replace('HU_', '')] = g('prior')
            tabs.setdefault(re.sub(r'\[\d+\]$', '', path), []).append(g('prior'))
    out[n] = dict(
        repaired=fixed,
        sha256=hashlib.sha256(open(R + p, 'rb').read()).hexdigest(),
        bytes=os.path.getsize(R + p),
        categories=cat,
        weights=w,
        priors=pr,
        catsum=sum(cat.values()),
        prior_tablak={k: [len(v), round(sum(v), 6)] for k, v in tabs.items()},
    )
    print(n, 'javított JSON' if fixed else '', 'kat', len(cat), sum(cat.values()), 'súly', len(w), 'prior', [(len(v), round(sum(v), 6)) for v in tabs.values()])
a, b = out['289X']['weights'], out['289X']['priors']
print('prior == súly/100000 mind:', all(abs(a[k] / 1e5 - v) < 1e-12 for k, v in b.items()), len(b))
for n in out:
    if n != '289X':
        o = out[n]['weights']
        ch = {k: (o.get(k), a.get(k)) for k in sorted(set(o) | set(a)) if o.get(k) != a.get(k)}
        print('DIFF', n, '-> 289X', len(ch), dict(list(ch.items())[:45]))
H = -sum(v * math.log2(v) for v in b.values())
print('entrópia bit', H, 'max', math.log2(39), 'effektív', 2**H)
Q = R + '09_UNICAGD_289X/ORIGINAL_ARTIFACTS/'


def rd(f):
    return open(Q + f, 'rb').read()


m = json.loads(rd('UNICAGD_289X.manifest.json'))
for f in m['files']:
    x = rd(f['name'])
    print(f['name'], len(x) == f['size_bytes'], hashlib.sha256(x).hexdigest() == f['sha256'], hashlib.sha3_512(x).hexdigest() == f['sha3_512'])
i = json.loads(rd('UNICAGD_289X.integrity.json'))
x = rd('UNICAGD_289X.manifest.json')
print('manifest sha', hashlib.sha256(x).hexdigest() == i['manifest_sha256'], hashlib.sha3_512(x).hexdigest() == i['manifest_sha3_512'])
s = base64.b64decode(json.loads(rd('UNICAGD_289X.signature.json'))['signature_b64'])
print(
    'aláírás hossza (Ed25519 = 64 bájt):',
    len(s),
    'sha256(manifest hash)?',
    s == hashlib.sha256(i['manifest_sha256'].encode()).digest(),
    s == hashlib.sha256(bytes.fromhex(i['manifest_sha256'])).digest(),
)
pb = rd('UNICAGD_289X.pb')
print('pb fej', pb[:48].hex(), pb[:32])
print('proto package', re.search(rb'package (\w+)', rd('UNICAGD_289X.proto'))[1])
json.dump(out, open(W + '/02_kutatas/lineage.json', 'w'), indent=1, ensure_ascii=False)
