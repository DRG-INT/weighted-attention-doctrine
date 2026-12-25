"""A kész könyvek ellenőrzése: szövegteljesség, tartalomjegyzék, számok, betűk, hivatkozások."""

import html
import importlib
import json
import re
import subprocess
import unicodedata

K = importlib.import_module('08_konyv')
A = K.A
src = json.load(open(K.ORIG + 'UNICAGD_289X.json'))
W = {}


def bejar(x):
    if isinstance(x, dict):
        if isinstance(x.get('id'), str) and 'weight_units' in x:
            W.setdefault(x['id'], set()).add(x['weight_units'])
        for v in x.values():
            bejar(v)
    elif isinstance(x, list):
        for v in x:
            bejar(v)


bejar(src)
nrm = lambda s: re.sub(r'[\W_]+', '', unicodedata.normalize('NFKC', s)).lower()
res = {}
for L in A.LANGS:
    pdf = f'{K.OUT}/{K.FILES[L]}.pdf'
    h = open(f'{K.OUT}/{K.FILES[L]}.html', encoding='utf-8').read()
    t = subprocess.run(['pdftotext', '-raw', pdf, '-'], capture_output=True, text=True).stdout
    pages = t.split('\f')
    T = nrm('\n'.join('\n'.join(l for l in p.split('\n') if l.strip() != str(i + 1)) for i, p in enumerate(pages)))
    miss = 0
    n = 0
    ph = K.print_html(L, {}, 0, {})[0]
    ph = re.sub(r'<b class="m m.">.</b>', '', ph)
    ph = re.sub(r'<svg.*?</svg>|<style>.*?</style>', '', ph, flags=re.S)
    for b in re.findall(r'<(?:p|li|dd|dt|td|th|h1|h2|h3|figcaption)\b[^>]*>(.*?)</(?:p|li|dd|dt|td|th|h1|h2|h3|figcaption)>', ph, flags=re.S):
        q = nrm(html.unescape(re.sub(r'<[^>]+>', '', b)))
        if len(q) < 4:
            continue
        n += 1
        if q not in T:
            miss += 1
            print(L, 'HIÁNY', html.unescape(re.sub(r'<[^>]+>', '', b))[:110])
    d = K.dests(pdf)
    toc = K.build(L)[1]
    bad = []
    for _k, i, _l, tt in toc:
        if nrm(tt) not in nrm(pages[d[i] - 1]):
            bad.append((i, tt))
    print(
        L,
        len(pages) - 1,
        'oldal; blokk',
        n,
        'hiányzik',
        miss,
        '; tartalom-hiba',
        bad,
        '; cikkek',
        {x: len(re.findall(f'class="art a{x}"', h)) for x in 'FIK'},
        'ábra',
        h.count('<figcaption><b>') - 0,
        'svg',
        h.count('<svg'),
        'dom',
        h.count('class="dom"'),
    )
    f = subprocess.run(['pdffonts', pdf], capture_output=True, text=True).stdout
    print('  beágyazatlan font:', [x for x in f.split('\n')[2:] if x and ' yes ' not in x][:3])
    print(
        '  �/mojibake:',
        len(re.findall('�|Ã|Å‘', t)),
        subprocess.run(['pdfinfo', pdf], capture_output=True, text=True).stdout.split('Page size:')[1].split('\n')[0],
    )
    ids = re.findall(r'\sid="([^"]+)"', h)
    print(
        '  dupla id',
        len(ids) - len(set(ids)),
        'törött link',
        [x for x in re.findall(r'href="#([^"]+)"', h) if x not in ids],
        'külső kérés',
        re.findall(r'(?:src|href)="https?[^"]*', h),
    )
    # a hianyzokat mondatonkent
    m = []
    for b in re.findall(r'<p\b[^>]*>(.*?)</p>', ph, flags=re.S):
        x = html.unescape(re.sub(r'<[^>]+>', '', b))
        if len(nrm(x)) > 3 and nrm(x) not in T:
            for s in re.split(r'(?<=[.!?:])\s+', x):
                if len(nrm(s)) > 3 and nrm(s) not in T:
                    m.append(s)
    rossz = []
    for s in m:
        q = nrm(s)
        if not any(q[:k] in T and q[k:] in T for k in range(1, len(q))):
            rossz.append(s)
    print('  oldaltörésen átnyúló mondat', len(m) - len(rossz), 'valóban hiányzó', rossz)
    jo, rossz = 0, []
    lapok = re.split(r'class="dom"', h)[1:]
    for x in lapok:
        az = re.search(r'id="d(\w+)"', x)[1].upper()
        sor = re.search(r'<p class="wp">(.*?)</p>', x, flags=re.S)[1]
        sz = re.findall(r'<b>([\d.,]+)</b>', sor)
        if len(sz) == 2 and W.get(az) == {int(sz[0].replace(',', ''))} and abs(float(sz[1].replace(',', '.')) * 100000 - int(sz[0].replace(',', ''))) < 1e-6:
            jo += 1
        else:
            rossz.append((az, sz, W.get(az)))
    print('  területlap súlya és priorja egyezik a forrással', jo, '/', len(lapok), rossz)
