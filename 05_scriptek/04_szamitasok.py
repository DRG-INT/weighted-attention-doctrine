"""A könyv számpéldái. Minden bemenet kitalált (szintetikus), a priorok a 289X-ből valók."""

import json
import math
import os

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = json.load(open(W + '/02_kutatas/lineage.json'))['289X']['priors']
D = ['CYBER_DEF', 'HYBRID_WAR', 'GLOBAL_TRADE', 'SUPPLY_CHAIN_INTEL', 'CLIMATE_SEC']
Q = ['SR', 'IC', 'CD', 'MR']
K = 20
M = 4
E = [
    ('E1', 'CYBER_DEF', [0.8, 0.6, 0.3, 0.5]),
    ('E2', 'CLIMATE_SEC', [0.95, 0.9, 0.9, 0.9]),
    ('E3', 'HYBRID_WAR', [0.2, 0.3, 0.1, 0.1]),
    ('E4', 'GLOBAL_TRADE', [0.7, 0.5, 0.6, 0.6]),
    ('E5', 'SUPPLY_CHAIN_INTEL', [0.9, 0.8, 0.7, 0.8]),
]
s = sum(P[d] for d in D)
pi = {d: P[d] / s for d in D}


def tracks(ev, K=K):
    r = {}
    for k, q in enumerate(Q):
        a = {d: K * pi[d] for d in D}
        for _, d, v in ev:
            a[d] += M * v[k]
        t = sum(a.values())
        r[q] = {d: a[d] / t for d in D}
    return r


out = dict(domains=D, prior=pi, K=K, M=M, evidence=E, steps=[tracks(E[:i]) for i in range(6)])
t = out['steps'][5]
out['range'] = {d: [min(t[q][d] for q in Q), max(t[q][d] for q in Q)] for d in D}
a = {d: K * pi[d] for d in D}
for _, d, _v in E:
    a[d] += M
a['HYBRID_WAR'] += M * 39
z = sum(a.values())
out['naiv40'] = {d: a[d] / z for d in D}
out['kappa'] = {k: {d: [min(tracks(E, k)[q][d] for q in Q), max(tracks(E, k)[q][d] for q in Q)] for d in D} for k in (5, 20, 80)}


def H(p):
    return -sum(x * math.log2(x) for x in p if x > 0)


h = [0.5, 0.3, 0.2]
out['eig'] = {'H0': H(h)}
for n, l, c in (('A', [0.9, 0.2, 0.2], 3), ('B', [0.6, 0.5, 0.1], 1), ('C', [0.5, 0.5, 0.5], 0.2)):
    y = sum(p * q for p, q in zip(h, l, strict=False))
    e = H(h) - y * H([p * q / y for p, q in zip(h, l, strict=False)]) - (1 - y) * H([p * (1 - q) / (1 - y) for p, q in zip(h, l, strict=False)])
    out['eig'][n] = dict(like=l, cost=c, eig=e, ratio=e / c)
out['entropy'] = dict(bits=H(P.values()), max=math.log2(39), eff=2 ** H(P.values()))
json.dump(out, open(W + '/02_kutatas/szamitasok.json', 'w'), indent=1)
if __name__ == '__main__':

    def f(d):
        return {k: round(100 * v, 1) for k, v in d.items()}

    print('prior', f(pi))
    print('tartomány', {d: [round(100 * x, 1) for x in v] for d, v in out['range'].items()})
    print('naiv', f(out['naiv40']))
    print('kappa', {k: {d: [round(100 * x, 1) for x in w] for d, w in v.items()} for k, v in out['kappa'].items()})
    print(out['eig'])
    print(out['entropy'])
