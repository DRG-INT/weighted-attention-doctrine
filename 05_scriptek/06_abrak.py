"""Illusztraciok, borito es elozekek SVG-ben, csak a Python alapkonyvtaraval.

Minden szam a 289X-bol, a szamitasok.json-bol vagy az audit.json-bol jon.
Futtatas: python3 06_abrak.py   -> 04_abrak/<nyelv>/<nev>.svg
"""

import html
import json
import math
import os
import re

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AUD = json.load(open(R + '/03_forras/matematika/UNICAGD_289X_math_complete.json', encoding='utf-8'))
SRC = AUD['source_snapshot']
SZ = json.load(open(R + '/02_kutatas/szamitasok.json', encoding='utf-8'))
CONTENT = SRC['metadata']['integrated_layers']['all_in_one_v1_1_1']['content']
CATS = CONTENT['weights']['categories']
LANGS = ('hu', 'en', 'fr')
COL = dict(zip([c['id'] for c in CATS], ['#257de0', '#f47230', '#00b894', '#f2a600', '#ee7fac', '#008a17'], strict=False))
INK, MUT, GRID, PAPER, BLUE = '#1b1f1c', '#565e59', '#d5dad5', '#e9ece6', '#257de0'
W = 456  # 114 mm, tehat 4 egyseg = 1 mm
SERIF = "'Iowan Old Style',Palatino,Georgia,serif"
SANS = "'Avenir Next','Helvetica Neue',Arial,sans-serif"
NB = '\u00a0'


def load_names():
    out = {}
    for lang in LANGS:
        names, cat = {}, None
        for line in open(f'{R}/03_forras/{lang}/2.txt', encoding='utf-8'):
            line = line.rstrip('\n')
            if line.startswith('== '):
                cat = line[3:]
            elif cat and '|' in line and '~' not in line:
                names[cat] = line.split('|')[0]
            elif line.count('~') == 7:
                f = line.split('~')
                names[f[0]] = f[1]
        out[lang] = names
    return out


NAMES = load_names()


def num(v, lang, dec=None):
    """Szam a nyelv szokasa szerint."""
    s = f'{v:,.{dec}f}' if dec is not None else f'{v:,}'
    if lang == 'en':
        return s
    s = s.replace(',', '_').replace('.', ',')
    s = s.replace('_', NB if v >= 10000 else '')
    return s


def esc(s):
    return html.escape(str(s).replace("'", '’'), quote=False)


def width(s, fs):
    return sum(0.3 if ch in "il.,:;'|!’ " else 0.85 if ch in 'mwMW' else 0.68 if ch.isupper() else 0.54 for ch in s) * fs


SHY = {
    k.replace('-', ''): k
    for k in (
        'dezin-formáció-nak Adat-kormányzás Kiber-fenyegetések Energia-piacok Kém-elhárítás elszámoltat-hatóság Rendellenes-ségek Járvány-tan Közegészség-ügy Világ-kereskedelem '
        'disin-formation Counter-terrorism Counter-intelligence account-ability Geo-economics Epidemi-ology Bio-security Behav-ioural '
        'désinfor-mation cyber-menaces Renseigne-ment approvi-sionne-ment responsa-bilité Géo-économie Épidémio-logie Bio-sécurité comporte-ments connais-sances Cyber-défense Gouver-nance'
    ).split()
}


def pieces(word, w, fs):
    """Tul hosszu szo tordelese a megadott elvalasztasi helyeken."""
    if width(word, fs) <= w:
        return [word]
    native = '-' in word
    h = word if native else SHY.get(word.replace("d'", '').replace("l'", ''))
    if not h:
        return [word]
    parts = h.split('-')
    if not native and len(word) > len(h.replace('-', '')):
        parts[0] = word[:2] + parts[0]
    out = [parts[0]]
    for p in parts[1:]:
        if width(out[-1] + p + '-', fs) <= w:
            out[-1] += p
        else:
            out.append(p)
    return [p + '-' for p in out[:-1]] + out[-1:]


def wrap(s, w, fs):
    lines, cur = [], ''
    for word in [q for p in s.split(' ') for q in pieces(p, w, fs)]:
        t = (cur + ' ' + word).strip()
        if cur and width(t, fs) > w:
            lines.append(cur)
            cur = word
        else:
            cur = t
    return lines + [cur]


def txt(s, x, y, fs=10.5, a='start', fill=INK, w=None, b=False, lh=1.22, serif=False, i=False, mid=False):
    s = re.sub(r' (?=[?!:;»])', NB, str(s))
    ls = wrap(s, w, fs) if w else [s]
    if mid:
        y -= (len(ls) - 1) * fs * lh / 2 - fs * 0.35
    sp = ''.join(f'<tspan x="{x:.1f}" y="{y + k * fs * lh:.1f}">{esc(t)}</tspan>' for k, t in enumerate(ls))
    return (
        f'<text font-family="{SERIF if serif else SANS}" font-size="{fs}" fill="{fill}" text-anchor="{a}"'
        f'{" font-weight=" + chr(34) + "600" + chr(34) if b else ""}{" font-style=" + chr(34) + "italic" + chr(34) if i else ""}>{sp}</text>'
    )


def rect(x, y, w, h, fill, rx=0, stroke=None, title=None, sw=1, extra=''):
    t = f'<title>{esc(title)}</title>' if title else ''
    st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    return f'<rect x="{x:.2f}" y="{y:.2f}" width="{max(w, 0):.2f}" height="{max(h, 0):.2f}" rx="{rx}" fill="{fill}"{st}{extra}>{t}</rect>'


def bar(x, y, w, h, fill, title=None):
    """Vizszintes sav, csak az adatvegen kerekitve."""
    r = min(3, w / 2, h / 2)
    t = f'<title>{esc(title)}</title>' if title else ''
    return (
        f'<path d="M{x:.1f} {y:.1f}h{w - r:.1f}a{r:.1f} {r:.1f} 0 0 1 {r:.1f} {r:.1f}v{h - 2 * r:.1f}'
        f'a{r:.1f} {r:.1f} 0 0 1 -{r:.1f} {r:.1f}h-{w - r:.1f}z" fill="{fill}">{t}</path>'
    )


def line(x1, y1, x2, y2, c=GRID, w=1, dash=None, arrow=False):
    d = f' stroke-dasharray="{dash}"' if dash else ''
    m = ' marker-end="url(#ny)"' if arrow else ''
    return f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"{d}{m}/>'


def circ(x, y, r, fill, stroke=None, sw=1, title=None):
    t = f'<title>{esc(title)}</title>' if title else ''
    s = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ''
    return f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.2f}" fill="{fill}"{s}>{t}</circle>'


DEF = (
    f'<defs><marker id="ny" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto-start-reverse">'
    f'<path d="M0 0L8 4L0 8z" fill="{INK}"/></marker></defs>'
)


def svg(body, h, w=W, label='', x0=0, y0=0, cls=''):
    d = DEF if 'url(#ny)' in body else ''
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{x0} {y0} {w} {h}" role="img" aria-label="{html.escape(label)}"'
        f'{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{d}{body}</svg>'
    )


def T(lang, hu, en, fr):
    return {'hu': hu, 'en': en, 'fr': fr}[lang]


def synth(lang):
    return T(lang, 'Szintetikus adat', 'Synthetic data', 'Données synthétiques')


def phyllo(n, cx, cy, step):
    g = math.pi * (3 - math.sqrt(5))
    return [(cx + step * math.sqrt(k + 0.5) * math.cos(k * g), cy + step * math.sqrt(k + 0.5) * math.sin(k * g)) for k in range(n)]


def dots(cx, cy, step, r):
    seq = [c['id'] for c in CATS for _ in range(c['weight_units'] // 100)]
    return ''.join(circ(x, y, r, COL[s]) for (x, y), s in zip(phyllo(1000, cx, cy, step), seq, strict=False))


# ---------------------------------------------------------------- abrak
def f_ezer(L):
    b = dots(W / 2, 196, 5.95, 4.3)
    for k, c in enumerate(CATS):
        x, y = (k % 2) * 232, 410 + (k // 2) * 28
        b += circ(x + 6, y, 5, COL[c['id']])
        b += txt(f'{NAMES[L][c["id"]]}', x + 17, y, 10, w=168, mid=True)
        b += txt(num(c['weight_units'], L), x + 218, y + 3.5, 10, 'end', MUT)
    return b, 482


def worst(row, s, sc):
    """A sor legrosszabb oldalaranya."""
    t = sum(v for _, v in row) * sc
    return max(max(s * s * v * sc / t**2, t**2 / (s * s * v * sc)) for _, v in row)


def squarify(items, x, y, w, h):
    """Egyszeru squarified treemap; items: [(id, ertek)] a forras sorrendjeben."""
    tot = sum(v for _, v in items)
    out, rest = [], list(items)
    while rest:
        s = min(w, h)
        sc = w * h / sum(v for _, v in rest)

        row = [rest[0]]
        while len(row) < len(rest) and worst(row + [rest[len(row)]], s, sc) <= worst(row, s, sc):
            row.append(rest[len(row)])
        t = sum(v for _, v in row) * sc / s
        p = 0
        for i, v in row:
            q = v * sc / t
            out.append((i, x + p, y, q, t) if w <= h else (i, x, y + p, t, q))
            p += q
        if w <= h:
            y, h = y + t, h - t
        else:
            x, w = x + t, w - t
        rest = rest[len(row) :]
    assert tot
    return out


def f_terkep(L):
    H, b = 610, ''
    rows = [(CATS[0], CATS[1]), (CATS[2], CATS[3]), (CATS[4], CATS[5])]
    y = 0
    for pair in rows:
        tot = sum(c['weight_units'] for c in pair)
        h = H * tot / 100000
        x = 0
        for c in pair:
            w = W * c['weight_units'] / tot
            wt = {d['id']: d['weight_units'] for d in c['domains']}
            for i, rx, ry, rw, rh in squarify(list(wt.items()), x, y, w, h):
                nm = NAMES[L][i]
                b += rect(rx + 1, ry + 1, rw - 2, rh - 2, COL[c['id']], 2, title=f'{nm}: {num(wt[i], L)}', extra=' fill-opacity=".2"')
                b += rect(rx + 1, ry + 1, rw - 2, 4, COL[c['id']])
                fs = 9.6
                while fs > 7.4 and (max(width(q, fs) for q in wrap(nm, rw - 9, fs)) > rw - 9 or len(wrap(nm, rw - 9, fs)) * fs * 1.15 > rh - 24):
                    fs -= 0.2
                b += txt(nm, rx + 5, ry + 9 + fs, round(fs, 1), w=rw - 9, lh=1.15)
                b += txt(num(wt[i], L), rx + 5, ry + rh - 6, 8.6, fill=MUT)
            x += w
        y += h
    for k, c in enumerate(CATS):
        x, yy = (k % 2) * 232, H + 18 + (k // 2) * 17
        b += rect(x, yy - 5, 10, 10, COL[c['id']], 2) + txt(NAMES[L][c['id']], x + 16, yy + 3.5, 9.6)
    return b, H + 62


def f_priorok(L):
    b, y, x0 = '', 14, 226
    sc = (W - x0 - 32) / 62
    for v in (0, 20, 40, 60):
        b += line(x0 + v * sc, 6, x0 + v * sc, 627)
        b += txt(v, x0 + v * sc, 638, 9, 'middle', MUT)
    for c in CATS:
        for d in c['domains']:
            v = d['weight_units'] / 100
            b += txt(NAMES[L][d['id']], x0 - 7, y + 3.2, 9.3 if width(NAMES[L][d['id']], 9.3) < x0 - 8 else 8.2, 'end')
            b += bar(x0, y - 4.6, v * sc, 9.2, COL[c['id']], f'{NAMES[L][d["id"]]}: {num(v / 1000, L, 3)}')
            b += txt(num(v, L, 0), x0 + v * sc + 5, y + 3.2, 9, fill=MUT)
            y += 14.6
        y += 8
    return b, 644


def f_nevezo(L):
    b = ''
    for k, (den, p, lab) in enumerate(
        ((321100, '0,0193', T(L, '28 kategória', '28 categories', '28 catégories')), (100000, '0,062', T(L, '6 kategória', '6 categories', '6 catégories')))
    ):
        y = 26 + k * 74
        w = W * den / 321100
        b += rect(0, y, w, 26, GRID, 2) + rect(0, y, W * 6200 / 321100, 26, BLUE, 2)
        b += txt(f'6200 / {num(den, L)} = {p.replace(",", ".") if L == "en" else p}'.replace('6200', num(6200, L)), 0, y - 8, 12, b=True)
        b += txt(lab, w - 6, y + 17, 10, 'end', INK)
    return b, 134


def f_entropia(L):
    x0, x1, y = 10, W - 10, 66
    e = SZ['entropy']

    def X(v):
        return x0 + (x1 - x0) * v / e['max']

    b = line(x0, y, x1, y, MUT, 2)
    b += circ(x0, y, 5, INK) + circ(x1, y, 5, INK) + circ(X(e['bits']), y, 7, BLUE, '#fff', 2)
    b += txt('0 bit', x0 - 5, y + 24, 10.5) + txt(
        T(L, 'egy terület visz mindent', 'one field takes everything', 'un domaine prend tout'), x0 - 5, y + 38, 10, fill=MUT, w=120
    )
    b += txt(f'{num(e["max"], L, 2)} bit' + ('s' if L != 'hu' else ''), x1 + 5, y + 24, 10.5, 'end') + txt(
        T(L, 'mind egyforma', 'all equal', 'tous égaux'), x1 + 5, y + 38, 10, 'end', MUT
    )
    b += line(X(e['bits']), y - 9, X(e['bits']), y - 24, MUT)
    b += txt(f'289X: {num(e["bits"], L, 2)} bit' + ('s' if L != 'hu' else ''), X(e['bits']) + 8, y - 30, 13, 'end', b=True)
    for k in range(39):
        b += rect(x0 + 118 + k * 5.2, y + 17, 3.2, 14, BLUE if k < 36 else GRID, 1)
    b += rect(x0 + 118 + 36 * 5.2, y + 17, 3.2 * 0.9, 14, BLUE, 1)
    b += txt(T(L, '36,9 egyforma terület a 39-ből', '36.9 equal fields out of 39', '36,9 domaines égaux sur 39'), x0 + 118, y + 46, 10, fill=MUT)
    return b, 122


def box(x, y, w, h, s, fs=11, fill='#fff', stroke=INK, b=False, col=INK):
    return rect(x, y, w, h, fill, 4, stroke) + txt(s, x + w / 2, y + h / 2, fs, 'middle', col, w - 12, b, mid=True)


def f_lanc(L):
    n = (T(L, 'Jel', 'Signal', 'Signal'), T(L, 'Bizonyíték', 'Evidence', 'Preuve'), T(L, 'Következtetés', 'Inference', 'Inférence'))
    q = (
        T(L, 'Melyik kérdésünkre felel?', 'Which question does it answer?', 'À quelle question répond-il ?'),
        T(L, 'Melyik két magyarázatot választja el?', 'Which two explanations does it tell apart?', 'Quelles explications départage-t-elle ?'),
    )
    b = ''
    for k, s in enumerate(n):
        b += box(k * 172, 40, 112, 46, s, 13, b=True)
    for k in (0, 1):
        x = 112 + k * 172
        b += line(x, 63, x + 58, 63, INK, 1.5, arrow=True)
        b += line(x + 28, 34, x + 28, 92, BLUE, 3)
        b += txt(q[k], x + 30, 112, 10.5, 'middle', INK, 118)
    b += f'<path d="M400 86V166H56V92" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 4" marker-end="url(#ny)"/>'
    b += txt(T(L, 'R: új kérdés a gyűjtésnek', 'R: a new question for collection', 'R : une nouvelle question à la collecte'), 228, 182, 10.5, 'middle')
    b += txt(T(L, '1. kapu', 'Gate 1', 'Porte 1'), 142, 27, 10.5, 'middle', b=True) + txt(T(L, '2. kapu', 'Gate 2', 'Porte 2'), 314, 27, 10.5, 'middle', b=True)
    return b, 190


EV = [
    ('E1', 'CYBER_DEF', ('kikötői közlemény', 'port statement', 'communiqué du port')),
    ('E2', 'CLIMATE_SEC', ('viharadatok', 'storm data', 'données de la tempête')),
    ('E3', 'HYBRID_WAR', ('névtelen állítás', 'anonymous claim', 'affirmation anonyme')),
    ('E4', 'GLOBAL_TRADE', ('hajózási adatok', 'shipping data', 'données maritimes')),
    ('E5', 'SUPPLY_CHAIN_INTEL', ('vámstatisztika', 'customs statistics', 'statistiques douanières')),
]
CATOF = {d['id']: c['id'] for c in CATS for d in c['domains']}


def f_vektor(L):
    b, q = '', {e[0]: e[2] for e in SZ['evidence']}
    for k, d in enumerate(('SR', 'IC', 'CD', 'MR')):
        b += txt(d, 170 + k * 74, 12, 11, b=True)
    for r, (i, _d, nm) in enumerate(EV):
        y = 26 + r * 32
        b += txt(i, 0, y + 11, 11, b=True) + txt(nm[LANGS.index(L)], 22, y + 11, 10.5)
        for k, v in enumerate(q[i]):
            x = 170 + k * 74
            b += rect(x, y + 3, 38, 10, GRID, 2) + bar(x, y + 3, 38 * v, 10, BLUE, f'{i}: {num(v, L, 2)}')
            b += txt(num(v, L, 2 if v == 0.95 else 1), x + 43, y + 12, 9.6, fill=MUT)
    b += txt(synth(L), W, 192, 9.5, 'end', MUT, i=True)
    return b, 196


ORD = SZ['domains']


def rng(b, L, data, y0, x0, xw, lo, hi, step=34, prior=True):
    def X(v):
        return x0 + xw * (v * 100 - lo) / (hi - lo)

    for r, d in enumerate(ORD):
        y = y0 + r * step
        a, z = data[d]
        b += rect(X(a), y - 5, max(X(z) - X(a), 2), 10, COL[CATOF[d]], 3, title=f'{num(a * 100, L, 1)}–{num(z * 100, L, 1)}')
        if prior:
            b += circ(X(SZ['prior'][d]), y, 4.5, '#fff', INK, 1.6)
    return b


def axis(x0, xw, lo, hi, ticks, y0, y1, L):
    b = ''
    for t in ticks:
        x = x0 + xw * (t - lo) / (hi - lo)
        b += line(x, y0, x, y1) + txt(f'{t}' + ('%' if L == 'en' else NB + '%' if L == 'fr' else '%'), x, y1 + 13, 9.5, 'middle', MUT)
    return b


def f_savok(L):
    x0, xw = 150, 292
    b = axis(x0, xw, 10, 30, (10, 15, 20, 25, 30), 8, 186, L)
    b = rng(b, L, SZ['range'], 26, x0, xw, 10, 30, 36)
    for r, d in enumerate(ORD):
        a, z = SZ['range'][d]
        b += txt(NAMES[L][d], 0, 26 + r * 36, 10.5, w=138, mid=True)
        b += txt(f'{num(a * 100, L, 1)}–{num(z * 100, L, 1)}', x0 + xw * (z * 100 - 10) / 20 + 9, 26 + r * 36 + 17, 9.6, 'middle', MUT)
    b += circ(6, 218, 4.5, '#fff', INK, 1.6) + txt(T(L, 'kezdő arány', 'starting share', 'part initiale'), 16, 221.5, 10)
    b += rect(108, 213, 24, 10, MUT, 3) + txt(T(L, 'a négy sáv tartománya', 'range of the four tracks', 'plage des quatre pistes'), 138, 221.5, 10)
    b += txt(synth(L), W, 221.5, 9.5, 'end', MUT, i=True)
    return b, 228


def f_negyven(L):
    b = txt(T(L, 'Négy sáv', 'Four tracks', 'Quatre pistes'), 150, 12, 11, b=True) + txt(
        T(L, 'Puszta darabszám', 'Bare head count', 'Simple décompte'), 312, 12, 11, b=True
    )
    for x0 in (150, 312):
        for t in (0, 50, 100):
            x = x0 + 132 * t / 100
            b += line(x, 22, x, 196) + txt(t, x, 208, 9.5, 'middle', MUT)
    b = rng(b, L, SZ['range'], 40, 150, 132, 0, 100, 36, prior=False)
    for r, d in enumerate(ORD):
        y, v = 40 + r * 36, SZ['naiv40'][d] * 100
        b += txt(NAMES[L][d], 0, y, 10.5, w=138, mid=True) + bar(312, y - 5, max(132 * v / 100, 2), 10, COL[CATOF[d]])
        a, z = SZ['range'][d]
        b += txt(f'{num(a * 100, L, 1)}–{num(z * 100, L, 1)}', 150 + 1.32 * z * 100 + 6, y + 3.6, 9.6, fill=MUT)
        b += txt(num(v, L, 0), 312 + 1.32 * v + (6 if v < 60 else -6), y + 3.6, 9.6, 'start' if v < 60 else 'end', MUT if v < 60 else INK)
    b += txt(T(L, 'a figyelem százaléka', 'per cent of attention', 'pour cent de l’attention'), 150, 224, 9.6, fill=MUT) + txt(
        synth(L), W, 224, 9.5, 'end', MUT, i=True
    )
    return b, 230


def f_kappa(L):
    b = ''
    for k, kk in enumerate(('5', '20', '80')):
        x0 = 128 + k * 113
        b += txt(f'K = {kk}', x0, 12, 11, b=True)
        for t in (10, 20, 30):
            x = x0 + 96 * (t - 5) / 27
            b += line(x, 22, x, 196) + txt(t, x, 208, 9.5, 'middle', MUT)
        b = rng(b, L, SZ['kappa'][kk], 40, x0, 96, 5, 32, 36)
    for r, d in enumerate(ORD):
        b += txt(NAMES[L][d], 0, 40 + r * 36, 10.2, w=118, mid=True)
    b += (
        circ(6, 224, 4.5, '#fff', INK, 1.6)
        + txt(T(L, 'kezdő arány, százalék', 'starting share, per cent', 'part initiale, en pour cent'), 16, 227.5, 10)
        + txt(synth(L), W, 227.5, 9.5, 'end', MUT, i=True)
    )
    return b, 234


def f_ellentmondas(L):
    d = (
        (
            T(L, 'Adat az adattal', 'Data against data', 'Donnée contre donnée'),
            T(L, 'Ugyanazt mérték?', 'Did both measure the same thing?', 'A-t-on mesuré la même chose ?'),
        ),
        (
            T(L, 'Értelmezés az értelmezéssel', 'Interpretation against interpretation', 'Interprétation contre interprétation'),
            T(L, 'Melyik adat volna meglepő az egyik szerint?', 'Which data would surprise one of them?', 'Quelle donnée surprendrait l’une d’elles ?'),
        ),
        (
            T(L, 'Terület a területtel', 'Field against field', 'Domaine contre domaine'),
            T(L, 'Ugyanazt értik a szón?', 'Do they mean the same by the word?', 'Donnent-ils au mot le même sens ?'),
        ),
        (
            T(L, 'Elbeszélés a szerkezettel', 'Narrative against structure', 'Récit contre structure'),
            T(L, 'Melyik szám nem engedi?', 'Which number won’t have it?', 'Quel nombre s’y oppose ?'),
        ),
    )
    b = ''
    for k, (a, q) in enumerate(d):
        x, y = (k % 2) * 234, (k // 2) * 148
        cx, cy = x + 111, y + 36
        if k == 0:
            b += circ(cx - 16, cy, 24, 'none', INK, 2) + circ(cx + 16, cy, 24, 'none', INK, 2)
        elif k == 1:
            b += circ(cx, cy + 14, 5, INK) + line(cx, cy + 10, cx - 40, cy - 22, INK, 2, arrow=True) + line(cx, cy + 10, cx + 40, cy - 22, INK, 2, arrow=True)
        elif k == 2:
            b += (
                rect(cx - 44, cy - 20, 40, 40, 'none', 0, INK, sw=2)
                + rect(cx + 4, cy - 20, 40, 40, 'none', 20, INK, sw=2)
                + line(cx - 4, cy, cx + 4, cy, INK, 2)
            )
        else:
            b += f'<path d="M{cx - 50} {cy + 14}C{cx - 20} {cy - 44} {cx + 20} {cy - 44} {cx + 50} {cy + 14}" fill="none" stroke="{INK}" stroke-width="2"/>'
            b += ''.join(rect(cx - 48 + j * 20, cy + 14 - h, 12, h, BLUE, 1) for j, h in enumerate((36, 10, 5, 14, 32)))
        b += txt(a, cx, y + 84, 11.5, 'middle', b=True, w=214) + txt(q, cx, y + 87 + 14 * len(wrap(a, 214, 11.5)), 10.5, 'middle', MUT, 200)
    return b, 272


ICD = [(1, 5), (5, 20), (20, 45), (45, 55), (55, 80), (80, 95), (95, 99)]
PHIA = [(0, 5), (10, 20), (25, 35), (40, 50), (55, 75), (80, 90), (95, 100)]


def f_mertek(L):
    b, x0, xw = '', 62, 376
    for t in range(0, 101, 20):
        b += line(x0 + xw * t / 100, 8, x0 + xw * t / 100, 96) + txt(f'{t}%' if L != 'fr' else f'{t}{NB}%', x0 + xw * t / 100, 110, 9.5, 'middle', MUT)
    for r, (nm, s) in enumerate((('ICD 203', ICD), (T(L, 'Brit', 'British', 'Royaume-Uni'), PHIA))):
        y = 18 + r * 42
        b += txt(nm, 0, y + 15, 10.5, b=True, w=58)
        for k, (a, z) in enumerate(s):
            b += rect(x0 + xw * a / 100 + 1, y, xw * (z - a) / 100 - 2, 24, BLUE, 2, title=f'{a}–{z}%', extra=f' fill-opacity="{0.25 + abs(k - 3) * 0.22:.2f}"')
    b += txt('289X', 0, 150, 10.5, b=True)
    g = (
        (T(L, 'bizalom', 'confidence', 'confiance'), T(L, 'alacsony · közepes · magas', 'low · medium · high', 'faible · moyenne · élevée')),
        (T(L, 'bizonytalanság', 'uncertainty', 'incertitude'), T(L, 'széles · szűk', 'wide · narrow', 'large · étroite')),
        (T(L, 'értelmezés', 'interpretation', 'interprétation'), T(L, 'szilárd · törékeny', 'stable · fragile', 'stable · fragile')),
    )
    for k, (a, c) in enumerate(g):
        x = x0 + k * 129
        b += rect(x, 134, 122, 46, '#fff', 4, INK) + txt(a, x + 62, 152, 10.5, 'middle', b=True) + txt(c, x + 62, 168, 9.2, 'middle')
    return b, 184


def f_retegek(L):
    n = (
        (T(L, 'Kormányzás', 'Governance', 'Gouvernance'), T(L, 'ki, milyen szabály szerint', 'who, and under what rule', 'qui, selon quelle règle')),
        (
            T(L, 'Meta-elemzés', 'Meta-analytics', 'Méta-analyse'),
            T(L, 'mennyire bízhatunk a módszerben', 'how far the method can be trusted', 'peut-on se fier à la méthode'),
        ),
        (
            T(L, 'Elemzési mag', 'Analytical core', 'Noyau analytique'),
            T(L, 'mit jelent, amit tudunk', 'what our knowledge means', 'ce que signifie ce que nous savons'),
        ),
        (
            T(L, 'Gyűjtési illesztőfelület', 'Collection interface', 'Interface de collecte'),
            T(L, 'mi érkezett, honnan', 'what came in, and from where', 'ce qui est arrivé, et d’où'),
        ),
    )
    b = ''
    for k, (a, c) in enumerate(n):
        y = k * 58
        b += (
            rect(98, y, 260, 48, '#fff' if k != 2 else '#dfeafa', 4, INK) + txt(a, 228, y + 21, 12.5, 'middle', b=True) + txt(c, 228, y + 37, 10, 'middle', MUT)
        )
    for x, y1, y2, s, a in (
        (66, 24, 136, T(L, 'vetítés tilos', 'no projection', 'projection interdite'), 'end'),
        (390, 140, 28, T(L, 'tekintély tilos', 'no authority', 'autorité interdite'), 'start'),
    ):
        xb = 98 if x < 200 else 358
        b += f'<path d="M{xb} {y1}H{x}V{y2}H{xb + (-4 if x < 200 else 4)}" fill="none" stroke="{INK}" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#ny)"/>'
        m = 82
        b += circ(x, m, 9, '#fff', INK, 1.6) + line(x - 5, m - 5, x + 5, m + 5, INK, 2) + line(x + 5, m - 5, x - 5, m + 5, INK, 2)
        b += txt(s, x + (-14 if a == 'end' else 14), m, 10, a, w=50, mid=True)
    return b, 226


PERM = [
    'prescriptive_output',
    'optimization_allowed',
    'adaptive_learning',
    'profiling_allowed',
    'operational_detail_allowed',
    'live_control_allowed',
    'override_all_guards',
    'sandboxed',
]
PN = {
    'hu': ['előíró kimenet', 'optimalizálás', 'alkalmazkodó tanulás', 'profilalkotás', 'műveleti részlet', 'élő irányítás', 'védelmek felülírása', 'homokozó'],
    'en': ['prescriptive output', 'optimisation', 'adaptive learning', 'profiling', 'operational detail', 'live control', 'override of guards', 'sandboxed'],
    'fr': [
        'sortie prescriptive',
        'optimisation',
        'apprentissage adaptatif',
        'profilage',
        'détail opérationnel',
        'contrôle en direct',
        'levée des protections',
        'bac à sable',
    ],
}
ENV = SRC['COMPACTIBILITY_ENVELOPES']
ENVO = sorted(ENV, key=lambda e: int(ENV[e]['spec']['max_tier'][1:]))


def f_boritek(L):
    b = ''
    for k, s in enumerate(PN[L]):
        x = 192 + k * 29
        b += f'<text transform="translate({x + 4} 104) rotate(-55)" font-family="{SANS}" font-size="10" fill="{INK}">{esc(s)}</text>'
    for r, e in enumerate(ENVO):
        y = 128 + r * 25
        b += line(0, y + 12.5, W, y + 12.5)
        b += txt(e, 0, y + 3.5, 9.4) + txt(ENV[e]['spec']['max_tier'], 156, y + 3.5, 10, fill=MUT)
        for k, p in enumerate(PERM):
            on = ENV[e]['spec'][p]
            b += rect(186 + k * 29, y - 6, 12, 12, INK if on else '#fff', 2, INK if on else '#9aa29d', f'{PN[L][k]}: {on}')
    return b, 294


def f_eletciklus(L):
    n = {
        'hu': ['Építés', 'Elemzési használat', 'Fagyasztás', 'Archiválás', 'Megszüntetés'],
        'en': ['Construction', 'Analytical use', 'Freeze', 'Archive', 'Termination'],
        'fr': ['Construction', 'Usage analytique', 'Gel', 'Archivage', 'Cessation'],
    }[L]
    c = {
        'hu': [
            'az összegek és a szabályok ellenőrizve',
            'kész feladat, lezárt felülvizsgálat, műveleti nyomás vagy átértelmezés veszélye',
            'változtathatatlan kivonat, leíró adat, lenyomat',
            'inaktívvá nyilvánítva: csak idézhető',
        ],
        'en': [
            'sums and rules checked',
            'task complete, review ended, operational pressure or risk of reinterpretation',
            'immutable export, metadata, hash',
            'declared inactive: cite only',
        ],
        'fr': [
            'sommes et règles vérifiées',
            'tâche achevée, examen terminé, pression opérationnelle ou risque de réinterprétation',
            'copie immuable, métadonnées, empreinte',
            'déclaré inactif : citation seulement',
        ],
    }[L]
    b = ''
    for k, s in enumerate(n):
        y = k * 56
        b += rect(0, y, 156, 32, '#dfeafa' if k == 1 else '#fff', 4, INK) + txt(f'{k + 1}. {s}', 12, y + 20, 11.5, b=k == 1)
        if k < 4:
            b += line(30, y + 32, 30, y + 53, INK, 1.5, arrow=True) + txt(c[k], 176, y + 44, 10.5, w=276, mid=True)
    b += txt(T(L, 'itt tart a 289X', 'the 289X is here', 'le 289X en est ici'), 166, 76, 10, fill=MUT, i=True)
    return b, 258


def f_kocka(L):
    ax = {
        'hu': ['terület', 'jel', 'idővödör', 'bizalmi rekesz', 'réteg', 'jellemzősík', 'blokk'],
        'en': ['field', 'signal', 'time bucket', 'confidence bin', 'layer', 'feature plane', 'block'],
        'fr': ['domaine', 'signal', 'tranche de temps', 'case de confiance', 'couche', 'plan de caractéristiques', 'bloc'],
    }[L]
    b, ex = '', ['SUPPLY_CHAIN', 'E5', T(L, 'nap 12', 'day 12', 'jour 12'), T(L, 'közepes', 'medium', 'moyenne'), T(L, 'mag', 'core', 'noyau'), 'SR', '0 3']
    for k, a in enumerate(ax):
        x = k * 65.4
        on = k < 4
        b += rect(x, 34, 61, 60, '#dfeafa' if on else '#fff', 3, INK) + txt(a, x + 30.5, 54, 9.6 if L != 'fr' else 7.6, 'middle', w=57, b=True, lh=1.1)
        b += txt(ex[k], x + 30.5, 86, 8.2 if k else 7, 'middle', MUT)
    b += f'<path d="M0 26V20H257V26M262 102V108H453V102" fill="none" stroke="{INK}" stroke-width="1.2"/>'
    b += txt(T(L, 'a gyűjtési kocka négy tengelye', 'the four axes of the collection cube', 'les quatre axes du cube de collecte'), 128, 13, 10.5, 'middle')
    b += txt(
        T(L, 'rögzített vagy a tárban keletkező tengelyek', 'fixed, or added by the store', 'axes fixes ou ajoutés par l’entrepôt'),
        357,
        124,
        10.5,
        'middle',
        w=190,
    )
    b += txt(T(L, 'A példa kitalált.', 'The example is invented.', 'L’exemple est inventé.'), 0, 124, 9.5, fill=MUT, i=True)
    return b, 144


def f_ido(L):
    s = [1e-9, 1e-3, 1, 60, 3600, 86400, 604800, 2.63e6]
    n = {
        'hu': ['nanomp.', 'ezredmp.', 'másodperc', 'perc', 'óra', 'nap', 'hét', 'hónap'],
        'en': ['nanosec.', 'millisec.', 'second', 'minute', 'hour', 'day', 'week', 'month'],
        'fr': ['nanosec.', 'millisec.', 'seconde', 'minute', 'heure', 'jour', 'semaine', 'mois'],
    }[L]

    def X(v):
        return 14 + (W - 40) * (math.log10(v) + 9) / (math.log10(2.63e6) + 9)

    b = line(8, 76, W - 6, 76, MUT, 2)
    for k, (v, a) in enumerate(zip(s, n, strict=False)):
        x, up = X(v), k % 2 == 0
        b += circ(x, 76, 5, BLUE, '#fff', 1.5) + line(x, 82 if not up else 70, x, 94 if not up else 58, MUT)
        b += txt(a, x, 106 if not up else 52, 10, 'middle' if k not in (0, 7) else 'start' if k == 0 else 'middle')
    for a, z, y, t in (
        (1e-9, 1e-3, 22, T(L, 'gyors jelek', 'fast signals', 'signaux rapides')),
        (60, 3600, 22, T(L, 'hadjáratok', 'campaigns', 'campagnes')),
        (86400, 2.63e6, 136, T(L, 'stratégiai kérdések', 'strategic questions', 'questions stratégiques')),
    ):
        b += line(X(a), y, X(z), y, INK, 3)
        b += txt(t, min((X(a) + X(z)) / 2, W - 62), y + (-8 if y < 50 else 15), 10.5, 'middle', b=True)
    return b, 158


def f_eig(L):
    b, e = '', SZ['eig']
    h = (
        T(L, 'várható haszon, bit', 'expected gain, bits', 'gain attendu, bits'),
        T(L, 'költség', 'cost', 'coût'),
        T(L, 'haszon / költség', 'gain / cost', 'gain / coût'),
    )
    for k, s in enumerate(h):
        b += txt(s, 34 + k * 146, 12, 10.5, b=True)
    for r, q in enumerate('ABC'):
        y = 34 + r * 32
        b += txt(q, 4, y + 5, 14, b=True)
        for k, (v, m, dec) in enumerate(((e[q]['eig'], 0.45, 2), (e[q]['cost'], 3.4, 1 if q == 'C' else 0), (e[q]['ratio'], 0.15, 3))):
            x, w = 34 + k * 146, 92 * v / m
            v = abs(v)
            b += line(x, y - 9, x, y + 9, MUT) + (bar(x, y - 5, w, 10, BLUE if k != 1 else '#9aa29d') if v > 1e-9 else '')
            b += txt(num(v, L, dec) if v > 1e-9 else '0', x + max(w, 0) + 6, y + 3.6, 10, fill=MUT)
    b += txt(synth(L), W, 126, 9.5, 'end', MUT, i=True)
    return b, 130


def f_utvonal(L):
    rt = SRC['metadata'].get('routing') or find(SRC, 'routing')
    dm = rt['selective_hybrid']['domains']
    b, x0, xw = '', 118, 326
    for t in (0, 0.2, 0.4, 0.6, 0.8, 1):
        b += line(x0 + xw * t, 8, x0 + xw * t, 122) + txt(num(t, L, 1), x0 + xw * t, 136, 9.5, 'middle', MUT)
    for r, (k, nm) in enumerate(
        (
            ('ENV', T(L, 'környezet', 'environment', 'environnement')),
            ('SECURITY', T(L, 'biztonság', 'security', 'sécurité')),
            ('ECON', T(L, 'gazdaság', 'economy', 'économie')),
        )
    ):
        s, y = dm[k]['speculative'], 28 + r * 38
        lo, hi, ac = s['T_low'], s['T_high'], s['early_accept_confidence']
        off = s.get('early_accept_enabled') is False
        b += txt(nm, 0, y + 4, 11, b=True) + rect(x0 + xw * lo, y - 5, xw * (hi - lo), 10, BLUE, 3)
        b += txt(f'{num(lo, L, 2)}–{num(hi, L, 2)}', x0 + xw * (lo + hi) / 2, y + 17, 9.4, 'middle', MUT)
        b += circ(x0 + xw * ac, y, 5.5, '#fff' if off else INK, INK, 1.8) + txt(num(ac, L, 2), x0 + xw * ac, y + 18, 9.4, 'middle', MUT)
    b += rect(0, 151, 22, 9, BLUE, 3) + txt(T(L, 'két küszöb köze', 'between thresholds', 'entre les seuils'), 28, 159, 9.8)
    b += circ(150, 155.5, 5, INK) + txt(T(L, 'korai elfogadás', 'early acceptance', 'acceptation anticipée'), 160, 159, 9.8)
    b += circ(290, 155.5, 5, '#fff', INK, 1.8) + txt(T(L, 'kikapcsolva', 'switched off', 'désactivée'), 300, 159, 9.8)
    return b, 166


def find(o, key):
    if isinstance(o, dict):
        if key in o:
            return o[key]
        o = list(o.values())
    if isinstance(o, list):
        for v in o:
            r = find(v, key)
            if r is not None:
                return r
    return None


def status(s):
    return 'F' if s.startswith('SOURCE') else 'I' if s.startswith('FORMALIZATION') else 'K'


def f_statusz(L):
    g = {k: [f['id'][:3] for f in AUD['mathematical_catalog'] if status(f['status']) == k] for k in 'FIK'}
    nm = {
        'F': T(L, 'a forrás állítja', 'stated by the source', 'énoncé par la source'),
        'I': T(L, 'a forrás matematikai alakja', 'mathematical form of the source', 'forme mathématique de la source'),
        'K': T(L, 'javaslat vagy feltevés', 'proposal or assumption', 'proposition ou hypothèse'),
    }
    b = ''
    for k, c in enumerate('FIK'):
        x = k * 156
        for j, i in enumerate(g[c]):
            xx, y = x + (j % 5) * 28, (j // 5) * 28
            st = {'F': (INK, INK, '#fff'), 'I': ('#cfe0f8', '#cfe0f8', INK), 'K': ('#fff', MUT, INK)}[c]
            b += rect(xx, y, 24, 24, st[0], 3, st[1]) + txt(i[1:], xx + 12, y + 16, 10, 'middle', st[2])
        b += txt(str(len(g[c])), x, 112, 18, b=True) + txt(nm[c], x + 28, 101, 10.5, w=112)
    return b, 122


def f_graf(L):
    cx, cy, b = W / 2, 118, ''
    six = [e for e in ENVO if e != 'LEADERSHIP_INTEL_META']
    b += f'<path d="M{cx - 14} {cy - 17}C{cx - 60} {cy - 92} {cx + 60} {cy - 92} {cx + 15} {cy - 21}" fill="none" stroke="{INK}" stroke-width="2.4" marker-end="url(#ny)"/>'
    b += txt(T(L, 'önmagát felügyeli', 'supervises itself', 'se supervise elle-même'), cx + 44, cy - 62, 10.5, i=True)
    b += line(cx, 252, cx, cy + 20, INK, 1.8, arrow=True)
    for k, e in enumerate(six):
        y, sg = 172 + (k // 2) * 40, -1 if k % 2 == 0 else 1
        b += (
            line(cx, y, cx + sg * 40, y, INK, 1.4)
            + rect(cx + (40 if sg > 0 else -188), y - 13, 148, 26, '#fff', 4, INK)
            + txt(e, cx + sg * 114, y + 3.6, 9, 'middle')
        )
    b += rect(cx - 92, cy - 17, 184, 34, '#dfeafa', 4, INK, sw=1.6) + txt('LEADERSHIP_INTEL_META', cx, cy + 4, 10.4, 'middle', b=True)
    return f'<g transform="translate(0 -24)">{b}</g>', 242


def f_f16(L):
    lim, b, y = 65504, '', 16
    x0 = 148

    def X(v):
        return x0 + (W - x0 - 44) * v / 100000

    for c in CATS:
        b += txt(NAMES[L][c['id']], x0 - 8, y, 9.8, 'end', w=138, mid=True) + bar(x0, y - 5, X(c['weight_units']) - x0, 10, COL[c['id']])
        b += txt(num(c['weight_units'], L), X(c['weight_units']) + 5, y + 3.5, 9.6, fill=MUT)
        y += 27
    b += txt(T(L, 'összesen', 'total', 'total'), x0 - 8, y + 4, 10.5, 'end', b=True) + rect(x0, y - 6, X(lim) - x0, 12, '#9aa29d')
    b += rect(X(lim), y - 6, X(100000) - X(lim), 12, '#fff', 0, INK, extra=' stroke-dasharray="3 3"') + txt(num(100000, L), X(100000) + 5, y + 3.5, 9.6)
    b += line(X(lim), 4, X(lim), y + 14, INK, 1.6)
    b += txt(
        T(L, 'a float16 felső határa: 65 504', 'upper limit of float16: 65,504', 'limite du float16 : 65 504').replace('65 504', '65' + NB + '504'),
        X(lim),
        y + 28,
        10.2,
        'middle',
    )
    return b, y + 34


STEPS = {
    'hu': ['kérdés', 'boríték', 'területek', 'K és M', 'magyarázatok', 'bizonyítékok', 'sávok', 'ellentmondások', 'próba', 'mondat', 'ellenvélemény', 'zárás'],
    'en': ['question', 'envelope', 'fields', 'K and M', 'explanations', 'evidence', 'tracks', 'contradictions', 'test', 'sentence', 'dissent', 'close'],
    'fr': [
        'question',
        'enveloppe',
        'domaines',
        'K et M',
        'explications',
        'preuves',
        'pistes',
        'contradictions',
        'épreuve',
        'phrase',
        'avis contraire',
        'clôture',
    ],
}


def f_munkamenet(L):
    stop = {
        1: T(L, 'két mondat: két vizsgálat', 'two sentences: two inquiries', 'deux phrases : deux enquêtes'),
        2: T(L, 'tiltott cél: nem indul', 'forbidden aim: no start', 'but interdit : arrêt'),
        8: T(L, 'elbeszélés a szerkezettel: jelentés élére', 'narrative v. structure: to the front', 'récit contre structure : en tête'),
        9: T(L, 'megfordul a kép: törékeny', 'the picture turns: fragile', 'le tableau se renverse : fragile'),
    }
    b = ''
    for k, s in enumerate(STEPS[L]):
        c, r = k % 3, k // 3
        x, y = c * 156, r * 84
        b += rect(x, y, 140, 34, INK if k + 1 in stop else '#fff', 4, INK) + txt(
            f'{k + 1}. {s}', x + 70, y + 21, 11.2, 'middle', '#fff' if k + 1 in stop else INK
        )
        if k + 1 in stop:
            b += txt(stop[k + 1], x + 2, y + 48, 9.4, fill=MUT, w=122)
        if c < 2:
            b += line(x + 140, y + 17, x + 154, y + 17, INK, 1.4, arrow=True)
        elif r < 3:
            b += f'<path d="M{x + 132} {y + 34}V{y + 76}H70V{y + 83}" fill="none" stroke="{INK}" stroke-width="1.2" marker-end="url(#ny)"/>'
    return b, 290


def f_leszarmazas(L):
    d = [('CAGD 3.3', None), ('UWICAGD2 2.1.2', 321100), ('250X HU · 256X · 266X', 333100), ('257X', 100000), ('289X', 100000)]
    b, x0 = '', 150
    for k, (n, v) in enumerate(d):
        y = 16 + k * 34
        b += txt(n, 0, y + 4, 10.8, b=k == 4)
        if v:
            w = (W - x0 - 54) * v / 333100
            b += bar(x0, y - 6, w, 12, BLUE if k == 4 else '#9aa29d') + txt(num(v, L), x0 + w + 6, y + 4, 10, fill=MUT)
        else:
            b += txt(
                T(L, '156 súly, közös nevező nélkül', '156 weights, no common denominator', '156 poids, sans dénominateur commun'), x0, y + 4, 10, fill=MUT
            )
    return b, 170


# ---------------------------------------------------------------- resznyitok, lapok, borito
def opener(k):
    """Reszenkent egy rajz a resz targyabol; 456 x 330."""
    b, cx, cy = '', 228, 165
    if k == 1:
        b = dots(cx, cy, 5.1, 3.6)
    elif k == 2:
        x = 0
        for c in CATS:
            for d in c['domains']:
                w = 456 * d['weight_units'] / 100000
                h = 330 * d['weight_units'] / 6200
                b += rect(x + 0.6, 330 - h, w - 1.2, h, COL[c['id']])
                x += w
    elif k == 3:
        for q, nm in enumerate(('SR', 'IC', 'CD', 'MR')):
            for d in ORD:
                pts = ' '.join(f'{20 + s * 83:.1f},{320 - (st[nm][d] - 0.08) * 1360:.1f}' for s, st in enumerate(SZ['steps']))
                b += f'<polyline points="{pts}" fill="none" stroke="{COL[CATOF[d]]}" stroke-width="2.6" stroke-linejoin="round" stroke-opacity="{0.95 - q * 0.2:.2f}"/>'
    elif k == 4:
        for s, c in ((-1, BLUE), (1, '#f47230')):
            b += ''.join(circ(cx + s * 62, cy, 9 + j * 9.5, 'none', c, 1.7) for j in range(16))
    elif k == 5:
        for j in range(4):
            r = 150 - j * 36
            b += rect(cx - r * 1.45, cy - r, r * 2.9, r * 2, 'none' if j != 2 else '#dfeafa', 6, INK, sw=2.4 - j * 0.4)
    elif k == 6:
        for i in range(21):
            for j in range(21):
                b += rect(
                    72 + i * 15, 8 + j * 15, 12.4, 12.4, BLUE, 1.5, extra=f' fill-opacity="{0.12 + 0.88 * abs(math.sin((i + 1) * (j + 1) * math.pi / 21)):.2f}"'
                )
    elif k == 7:
        for j in range(12):
            a, r = j * math.pi / 6 - math.pi / 2, 138
            x, y = cx + r * math.cos(a), cy + r * math.sin(a)
            st = j + 1 in (1, 2, 8, 9)
            b += circ(x, y, 19, INK if st else '#fff', INK, 1.8) + txt(j + 1, x, y + 5, 14, 'middle', '#fff' if st else INK)
            a2 = a + math.pi / 12
            if j < 11:
                b += circ(cx + r * math.cos(a2), cy + r * math.sin(a2), 2.2, INK)
    else:
        for j in range(39):
            w = [d['weight_units'] for c in CATS for d in c['domains']][j]
            i = [c['id'] for c in CATS for d in c['domains']][j]
            b += rect(0, j * 8.4, 456 * w / 6200, 5.4, COL[i])
    return svg(b, 330, label='')


def domain_dots(d):
    """Teruletlap rajza: pontonkent 100 egyseg."""
    n, c = d['weight_units'] // 100, COL[CATOF[d['id']]]
    b = ''.join(circ(x, y, 3.5, c) for x, y in phyllo(n, 45, 45, 5.1))
    return svg(b, 90, 90, '', cls='dd')


TITLE = {
    'hu': ('A súlyozott figyelem doktrínája', 'UNICAGD 289X: súlyok, priorok, szabályok', 'Lizicska Péter Pál'),
    'en': ('The Doctrine of Weighted Attention', 'UNICAGD 289X: weights, priors, rules', 'Péter Pál Lizicska'),
    'fr': ('La doctrine de l’attention pondérée', 'UNICAGD 289X : poids, priors, règles', 'Péter Pál Lizicska'),
}
CW, CH = 592, 840  # 148 x 210 mm


def cover(L):
    t, s, a = TITLE[L]
    fs = 61 if L == 'hu' else 60
    ls = {
        'hu': ['A súlyozott', 'figyelem', 'doktrínája'],
        'en': ['The Doctrine', 'of Weighted', 'Attention'],
        'fr': ['La doctrine', 'de l’attention', 'pondérée'],
    }[L]
    b = rect(0, 0, CW, CH, PAPER)
    b += dots(CW / 2, 556, 7.9, 5.7)
    for k, q in enumerate(ls):
        b += txt(q, 46, 104 + k * 62, fs, serif=True)
    b += txt(s, 48, 268, 16.5)
    b += txt(a, 48, 806, 15, b=True)
    return svg(b, CH, CW, t, cls='full')


def endpaper(front, side):
    """Ketoldalas elozek; side 0 = bal, 1 = jobb. Elol 39 szalag szovese, hatul 21 x 21 cella."""
    b = rect(0, 0, 2 * CW, CH, PAPER)
    ds = [(d['weight_units'], COL[c['id']]) for c in CATS for d in c['domains']]
    if front:
        y = 0
        for k, (w, c) in enumerate(ds):
            h = CH * w / 100000
            p = k * 0.5
            top = ' '.join(f'L{x} {y + 9 * math.sin(x / 94 + p):.1f}' for x in range(0, 2 * CW + 1, 16))
            bot = ' '.join(f'L{x} {y + h * 0.62 + 9 * math.sin(x / 94 + p):.1f}' for x in range(2 * CW, -1, -16))
            b += f'<path d="M0 {y + 9 * math.sin(p):.1f} {top} {bot}z" fill="{c}"/>'
            y += h
        x = 0
        for k, (w, c) in enumerate(ds):
            ww = 2 * CW * w / 100000
            y = 0
            for j, (v, _c) in enumerate(ds):
                h = CH * v / 100000
                if (j + k) % 2:
                    b += rect(x, y - 1 + 9 * math.sin((x + ww / 2) / 94 + j * 0.5), ww * 0.62, h * 0.62 + 2, c)
                y += h
            x += ww
    else:
        s = 34
        ox, oy = (2 * CW - 21 * s) / 2, (CH - 21 * s) / 2
        for i in range(-8, 29):
            for j in range(-3, 24):
                inside = 0 <= i < 21 and 0 <= j < 21
                q = abs(math.sin((i + 1) * (j + 1) * math.pi / 21))
                r = 3 + 11 * q if inside else 1.6
                k = sum(c['weight_units'] for c in CATS)
                col = MUT
                if inside:
                    u = (j * 21 + i + 0.5) / 441 * k
                    for c in CATS:
                        u -= c['weight_units']
                        if u < 0:
                            col = COL[c['id']]
                            break
                b += circ(ox + (i + 0.5) * s, oy + (j + 0.5) * s, r, col)
    return svg(b, CH, CW, '', x0=side * CW, cls='full')


FIGS = {k[2:]: v for k, v in list(globals().items()) if k.startswith('f_')}


def figure(name, lang, label=''):
    b, h = FIGS[name](lang)
    return svg(b, round(h, 1), label=label)


if __name__ == '__main__':
    n = 0
    for lg in LANGS:
        out = f'{R}/04_abrak/{lg}'
        os.makedirs(out, exist_ok=True)
        files = {k: figure(k, lg, k) for k in FIGS}
        files |= {f'nyito_{k}': opener(k) for k in range(1, 9)}
        files |= {'borito': cover(lg)}
        files |= {f'elozek_{a}_{b}': endpaper(a == 'elso', b == 'jobb') for a in ('elso', 'hatso') for b in ('bal', 'jobb')}
        for k, v in files.items():
            with open(f'{out}/{k}.svg', 'w', encoding='utf-8') as f:
                f.write(v)
            n += 1
    print(n, 'SVG')
