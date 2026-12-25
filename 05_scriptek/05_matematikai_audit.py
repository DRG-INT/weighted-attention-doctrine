"""A matematikai audit nyitott pontjainak eldontese szamitassal. Kimenet: 02_kutatas/audit.json"""

import json
import os
import struct

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
m = json.load(open(R + '/03_forras/matematika/UNICAGD_289X_math_complete.json'))
o = m['source_snapshot']
nodes = {}
nest = []
ref = []


def walk(x, p, par):
    me = par
    if isinstance(x, dict):
        nodes[p] = x
        me = p
        if par is not None:
            nest.append((p, par))
        if isinstance(x.get('ref'), str):
            ref.append((p, x['ref']))
        for k, v in x.items():
            walk(v, (p + '.' + k).strip('.'), me)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            walk(v, f'{p}[{i}]', me)


walk(o, '', None)
bad = [r for r in ref if r[1] not in nodes]


def cyc(E):
    adj = {}
    [adj.setdefault(a, set()).add(b) for a, b in E]
    st = {}
    out = []

    def d(u, path):
        st[u] = 1
        for v in adj.get(u, ()):
            if st.get(v) == 1:
                out.append(path[path.index(v) :] + [v] if v in path else [v])
            elif v not in st:
                d(v, path + [v])
        st[u] = 2

    for n in nodes:
        if n not in st:
            d(n, [n])
    return out


up = cyc(nest + ref)
down = cyc([(b, a) for a, b in nest] + ref)


def reach(E, s):
    adj = {}
    [adj.setdefault(a, []).append(b) for a, b in E]
    q = [s]
    S = {s}
    while q:
        for v in adj.get(q.pop(), ()):
            if v not in S:
                S.add(v)
                q.append(v)
    return S


P = 'COMPACTIBILITY_ENVELOPES.'
env = list(o['COMPACTIBILITY_ENVELOPES'])
TOP = P + 'LEADERSHIP_INTEL_META'
viaR = {e: TOP in reach(nest + ref, P + e) for e in env}
dele = {e: o['COMPACTIBILITY_ENVELOPES'][e]['spec']['governance_awareness']['delegation']['ref'] for e in env}
W = o['metadata']['integrated_layers']['all_in_one_v1_1_1']['content']['weights']['categories']


def f16(x):
    return struct.unpack('e', struct.pack('e', float(x)))[0]


ws = [d['weight_units'] for c in W for d in c['domains']]
pr = [w / 100000 for w in ws]
try:
    f16(100000)
    ov = False
except OverflowError:
    ov = True
s = 0.0
for p in pr:
    s = f16(s + f16(p))
ph = o['metadata']['domains']['physics']
out = dict(
    objektumok=len(nodes),
    beagyazas=len(nest),
    ref=len(ref),
    hibas_ref=bad,
    kor_gyermek_szulo=len(up),
    kor_szulo_gyermek=down,
    meta_elerheto_R_szerint=viaR,
    delegacio=dele,
    f16_osszsuly_tulcsordul=ov,
    f16_max=65504,
    f16_pontos_sulyok=sum(f16(w) == w for w in ws),
    f16_kategoria=all(f16(c['weight_units']) == c['weight_units'] for c in W),
    f16_pontos_priorok=sum(f16(p) == p for p in pr),
    f16_priorosszeg=s,
    f16_max_elteres=max(abs(f16(p) - p) for p in pr),
    fizika=(sum(d['weight_units'] for d in ph['domains']), ph['normalization']['total_units']),
    meret_csempe=[(n, n / 128) for n in (441, 9261)],
    f16_MB=9261**2 * 2 / 1e6,
)
json.dump(out, open(R + '/02_kutatas/audit.json', 'w'), ensure_ascii=False, indent=1)
print(json.dumps(out, ensure_ascii=False, indent=1))
