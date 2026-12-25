"""A konyv szedese: 03_forras -> HTML (nyomtatashoz es kepernyore), ket menetben a tartalomjegyzek miatt.

Futtatas: python3 08_konyv.py   (a PDF-hez Chromium es Playwright kell, lasd 09_pdf.mjs)
"""

import hashlib
import html
import importlib
import json
import os
import re
import subprocess
import sys

H = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, H)
A = importlib.import_module('06_abrak')
D = importlib.import_module('07_adatok')
R = os.path.dirname(H)
N, NN = '\u00a0', '\u202f'
OUT = R + '/01_konyvek'
FILES = {'hu': 'A-sulyozott-figyelem-doktrinaja', 'en': 'The-Doctrine-of-Weighted-Attention', 'fr': 'La-doctrine-de-l-attention-ponderee'}
ORIG = '/Volumes/_ARCHIVE/(14.) Unified Normative Intelligence and Cognitive Analytics for Global Development/09_UNICAGD_289X/ORIGINAL_ARTIFACTS/'


def typo(s, L):
    s = s.replace("'", '’').replace('...', '…')
    s = re.sub(r'(?<=\d) (?=\d{3}(?!\d))', N, s)
    if L == 'en':
        s = re.sub(r'(^|[\s(—*])"', lambda m: m[1] + '“', s).replace('"', '”')
    if L == 'fr':
        s = re.sub(r'(?<=\S) *([?!;]+)(?=\s|$|[»*)])', lambda m: NN + m[1], s)
        s = re.sub(r' :', N + ':', s).replace('« ', '«' + N).replace(' »', N + '»')
        s = re.sub(r'(\d) (pour cent|bits?|octets|unités|%)', r'\1' + N + r'\2', s)
    if L == 'hu':
        s = re.sub(r'(\d) (százalék|bit|bájt|egység)', r'\1' + N + r'\2', s)
    return s


def inl(s, L):
    s = html.escape(typo(s, L), quote=False)
    s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
    s = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', s)
    s = re.sub(r'\b([A-Za-z0-9]+(?:_[A-Za-z0-9]+)+)\b', lambda m: '<span class="id">' + m[1].replace('_', '_<wbr>') + '</span>', s)
    assert '*' not in s, s
    return s


def table(rows, L, cls='', num=()):
    h, *b = rows
    c = [' class="n"' if i in num else '' for i in range(len(h))]
    o = (
        f'<div class="tw"><table class="{cls}"><thead><tr>'
        + ''.join(f'<th scope="col"{c[i]}>{inl(x, L) or "&nbsp;"}</th>' for i, x in enumerate(h))
        + '</tr></thead><tbody>'
    )
    for r in b:
        o += '<tr>' + ''.join(f'<td{c[i]}>{inl(x, L)}</td>' for i, x in enumerate(r)) + '</tr>'
    return o + '</tbody></table></div>'


def dom(i):
    return next(d for c in A.CATS for d in c['domains'] if d['id'] == i)


def gen_table(k, L):
    nm, n = A.NAMES[L], A.num
    if k == 'tab_kat':
        rows = [D.TAB['kat'][L]] + [
            [nm[c['id']], n(c['weight_units'], L), str(len(c['domains'])), n(round(c['weight_units'] / len(c['domains'])), L)] for c in A.CATS
        ]
        return table(rows, L, '', (1, 2, 3))
    if k == 'tab_dim':
        return table(D.DIM[L], L, 'w3')
    if k == 'tab_lorn':
        return table([D.LORN[L][0]] + [[a, b, nm[c]] for a, b, c in D.LORN[L][1:]], L, 'wl')
    if k == 'tab_konyv':
        return table(D.KONYV[L], L, 'w2')
    if k == 'tab_metrika':
        return table([D.METH[L]] + [[a.replace('_', ' '), b] for a, b in zip(D.MET_ID, D.MET[L], strict=False)], L, 'w2')
    if k == 'tab_sulyok':
        rows = [D.TAB['sulyok'][L]] + [[nm[d['id']], d['id'], n(d['weight_units'], L), n(d['weight_units'] / 1e5, L, 3)] for c in A.CATS for d in c['domains']]
        return table(rows, L, 'small', (2, 3))
    if k == 'tab_levelek':
        rows = [D.TAB['levelek'][L]] + [[x['id'], nm[d['id']], n(x['weight_units'], L)] for c in A.CATS for d in c['domains'] for x in leaves(d)]
        return table(rows, L, 'small', (2,))
    if k == 'tab_fizika':
        rows = [D.TAB['fizika'][L]] + [[d['id'], d['name'], n(d['weight_units'], L)] for d in A.SRC['metadata']['domains']['physics']['domains']]
        return table(rows, L, 'small', (2,))
    if k == 'tab_boritek':
        y, no = D.YN[L]
        rows = [D.TAB['boritek'][L]]
        for e in A.ENVO:
            s = A.ENV[e]['spec']
            rows.append(
                [e, s['max_tier']] + [y if s[p] else no for p in ('sandboxed', 'prescriptive_output', 'operational_detail_allowed', 'live_control_allowed')]
            )
        return table(rows, L, 'small')
    raise KeyError(k)


LEAF = {}


def leaves(d):
    if not LEAF:

        def walk(o):
            if isinstance(o, dict):
                if o.get('id') and isinstance(o.get('leaves'), list) and o['leaves'] and isinstance(o['leaves'][0], dict):
                    LEAF[o['id']] = o['leaves']
                for v in o.values():
                    walk(v)
            elif isinstance(o, list):
                for v in o:
                    walk(v)

        walk(A.CONTENT)
    return LEAF.get(d['id'], [])


def hashes(L):
    o = ''
    man = json.load(open(ORIG + 'UNICAGD_289X.manifest.json')) if os.path.isdir(ORIG) else {}
    cache = R + '/02_kutatas/lenyomatok.json'
    if man:
        json.dump(
            {
                f: hashlib.sha256(open(ORIG + f, 'rb').read()).hexdigest()
                for f in ('UNICAGD_289X.json', 'UNICAGD_289X.proto', 'UNICAGD_289X.pb', 'UNICAGD_289X.manifest.json')
            },
            open(cache, 'w'),
            indent=1,
        )
    for f, h in json.load(open(cache)).items():
        o += f'<p class="hash"><strong>{f}</strong><br>{h[:32]}<wbr>{h[32:]}</p>'
    return o


def form(k, L):
    t, fields, head, rows = D.FORMS[L][k]
    o = f'<div class="form"><h3>{inl(t, L)}</h3>'
    for f, n in fields:
        o += f'<div class="fl"><span>{inl(f, L)}</span>' + '<i></i>' * n + '</div>'
    if head:
        o += (
            '<table><thead><tr>'
            + ''.join(f'<th scope="col">{inl(h, L) or "&nbsp;"}</th>' for h in head)
            + '</tr></thead><tbody>'
            + ''.join(f'<tr><td>{r}</td><td>&nbsp;</td><td>&nbsp;</td></tr>' for r in rows)
            + '</tbody></table>'
        )
    return o + '</div>'


def special(k, L):
    U = D.UI[L]
    if k == 'lenyomatok':
        return hashes(L)
    if k == 'kepletek':
        o = '<dl class="form-l">'
        for i, (f, *g) in enumerate(D.FORM):
            s = A.status(A.AUD['mathematical_catalog'][i]['status'])
            m = {'F': U['S'], 'I': U['I'], 'K': U['E']}[s]
            f = html.escape(f.replace('minden c-re', D.FALL[L]) if L != 'hu' else f, quote=False)
            if L == 'en':
                f = f.replace('100 000', '100,000').replace('10 000', '10,000').replace('9261', '9,261')
            f = f.replace('00 000', '00' + N + '000').replace('10 000', '10' + N + '000')
            o += f'<div><dt><b class="m m{s}">{m}</b><span>{i + 1:02d}</span>{f}</dt><dd>{inl(g[A.LANGS.index(L)], L)}</dd></div>'
        return o + '</dl>'
    if k == 'szotar':
        j = A.LANGS.index(L)
        o = [j] + [x for x in range(3) if x != j]
        nm = {'hu': ['Magyar', 'Angol', 'Francia'], 'en': ['Hungarian', 'English', 'French'], 'fr': ['Hongrois', 'Anglais', 'Français']}[L]
        key = str.maketrans('áéíóöőúüűâàçèêëîïôùûÉ', 'aeiooouuuaaceeeiiouuE')
        rows = sorted(D.GLOSS, key=lambda g: g[j].lower().translate(key))
        t = table([[nm[x] for x in o]] + [[r[x] for x in o] for r in rows], L, 'small w3')
        return t
    if k.startswith('urlap'):
        return form(int(k[-1]) - 1, L)
    if k == 'irodalom':
        return (
            '<div class="bib">'
            + ''.join(f'<p><strong>{html.escape(a, quote=False)}</strong> {html.escape(b, quote=False)} <em>[{D.ST[L][s]}]</em></p>' for s, a, b in D.BIB)
            + '</div>'
        )
    return gen_table(k, L)


def load(L):
    """Sorok -> blokkok; elso menetben a fejezetszamok, masodikban a HTML."""
    src = []
    for i in (0, 1, 2, 3, 4, 5, 6, 7, 8):
        src.append((i, [x.rstrip('\n') for x in open(f'{R}/03_forras/{L}/{i}.txt', encoding='utf-8') if x.strip()]))
    ch, ref = 0, {}
    for i, ls in src:
        for x in ls:
            if x.startswith('# ') and 0 < i < 8:
                ch += 1
                m = re.search(r' \{(\w+)\}$', x)
                if m:
                    ref[m[1]] = str(ch)
    return src, ref, ch


def build(L, web=False):
    """Visszaad: (torzs-HTML, tartalomjegyzek-tetelek)."""
    src, ref, _n = load(L)
    U, nm = D.UI[L], A.NAMES[L]
    mark = {'F': U['S'], 'I': U['I'], 'E': U['E'], 'K': U['E']}
    kind = {'F': 'F', 'I': 'I', 'E': 'K', 'K': 'K'}
    o, toc = [], []
    st = dict(ch=0, art=0, fig=0, tab=0, open=False)

    def close():
        if st['open']:
            o.append('</section>')
            st['open'] = False

    ul, trow, dl = [], [], []

    def flush():
        if ul:
            o.append('<ul>' + ''.join(f'<li>{x}</li>' for x in ul) + '</ul>')
            ul.clear()
        if trow:
            o.append(table(trow, L, 'w2 small'))
            trow.clear()
        if dl:
            o.append('<div class="ell">' + ''.join(dl) + '</div>')
            dl.clear()

    for fi, ls in src:
        cat, prev = None, ''
        for x in ls:
            x = re.sub(r'\[\[(\w+)\]\]', lambda m: ref[m[1]], x)
            if not x.startswith('- '):
                if ul:
                    flush()
            if not x.startswith('T: ') and trow:
                flush()
            if not x.startswith('D: ') and dl:
                flush()
            if x.startswith('@ '):
                close()
                t, q = x[2:].split('|')
                k = fi
                lab = '' if k == 8 else (f'{U["part"]} {U["parts"][k - 1]}' if L == 'en' else f'{U["parts"][k - 1]} {U["part"]}')
                o.append(
                    f'<section class="part" id="p{k}">{A.opener(k)}<h1>{f"<small>{lab}</small>" if lab else ""}{inl(t, L)}</h1><p>{inl(q, L)}</p></section>'
                )
                toc.append(('p', f'p{k}', lab, typo(t, L)))
            elif x.startswith('# '):
                close()
                t = re.sub(r' \{\w+\}$', '', x[2:])
                st['art'] = 0
                if 0 < fi < 8:
                    st['ch'] += 1
                    i, lab = f'c{st["ch"]}', str(st['ch'])
                else:
                    i, lab = f'x{len(toc)}', ''
                o.append(f'<section class="ch{" an" if fi == 8 else ""}" id="{i}"><h2>{f"<small>{lab}</small>" if lab else ""}{inl(t, L)}</h2>')
                st['open'] = True
                toc.append(('c', i, lab, typo(t, L)))
            elif x.startswith('## '):
                o.append(f'<h3>{inl(x[3:], L)}</h3>')
            elif x.startswith('== '):
                close()
                cat = x[3:]
            elif cat and '~' not in x:
                t, q = x.split('|')
                c = next(c for c in A.CATS if c['id'] == cat)
                i = 'k' + cat.lower()
                o.append(
                    f'<section class="ch cat" id="{i}" style="--c:{A.COL[cat]}"><h2>{inl(t, L)}</h2><p class="big"><b>{A.num(c["weight_units"], L)}</b> <span class="id">{cat.replace("_", "_<wbr>")}</span></p><p>{inl(q, L)}</p><ol class="cl">'
                    + ''.join(
                        f'<li><a href="#d{d["id"].lower()}">{inl(nm[d["id"]], L)}</a><span>{A.num(d["weight_units"], L)}</span></li>' for d in c['domains']
                    )
                    + '</ol></section>'
                )
                toc.append(('k', i, '', typo(t, L)))
            elif cat:
                i, t, q, ev, tr, li, pa, te = x.split('~')
                d = dom(i)
                U5 = U['f']
                lv = leaves(d)
                extra = (
                    f'<dt>{U["leaves"]}</dt><dd class="lv">'
                    + ', '.join(f'<span class="id">{v["id"].replace("_", "_<wbr>")}</span> {A.num(v["weight_units"], L)}' for v in lv)
                    + '</dd>'
                    if lv
                    else ''
                )
                o.append(
                    f'<section class="dom" id="d{i.lower()}" style="--c:{A.COL[cat]}"><header>{A.domain_dots(d)}<div><h3>{inl(t, L)}</h3><p><span class="id">{i.replace("_", "_<wbr>")}</span></p>'
                    f'<p class="wp">{U["weight"]} <b>{A.num(d["weight_units"], L)}</b> {U["prior"]} <b>{A.num(d["weight_units"] / 1e5, L, 3)}</b></p></div></header>'
                    f'<p class="q">{inl(q, L)}</p><dl><dt>{U5[1]}</dt><dd>{inl(ev, L)}</dd><dt>{U5[2]}</dt><dd>{inl(tr, L)}</dd><dt>{U5[3]}</dt><dd>{inl(li, L)}</dd>'
                    f'<dt>{inl(U5[4] + (" : " if L == "fr" else ": ") + nm[pa], L)}</dt><dd>{inl(te, L)}</dd>{extra}</dl></section>'
                )
            elif re.match(r'[FIEK]: ', x):
                st['art'] += 1
                k = x[0]
                no = f'{st["ch"]}.{st["art"]}'
                o.append(
                    f'<p class="art a{kind[k]}" id="a{no.replace(".", "-")}"><b class="m m{kind[k]}">{mark[k]}</b><span class="no">{no}</span> {inl(x[3:], L)}</p>'
                )
            elif x.startswith('T: '):
                trow.append(x[3:].split('|'))
            elif x.startswith('D: '):
                a, b, c, d = x[3:].split(' ~ ')
                n = len(dl) + 1
                dl.append(f'<div><h3><small>{n}</small>{inl(a, L)}</h3><p>{inl(b, L)}</p><p>{inl(c, L)}</p><p class="r">{inl(d, L)}</p></div>')
            elif x.startswith('- '):
                ul.append(inl(x[2:], L))
            elif x.startswith('> '):
                o.append(f'<blockquote><p>{inl(x[2:], L)}</p></blockquote>')
            elif x.startswith('%'):
                o.append(f'<p class="eq">{inl(x[1:], L)}</p>')
            elif x.startswith('!'):
                k, _, cap = x[1:].partition('|')
                if k in A.FIGS:
                    st['fig'] += 1
                    c = f'{st["fig"]}. {U["fig"]}' if L == 'hu' else f'{U["fig"]} {st["fig"]}'
                    s = A.figure(k, L, typo(cap, L))
                    # a nyilhegy azonositoja legyen egyedi a dokumentumban
                    s = s.replace('id="ny"', f'id="ny-{k}"').replace('url(#ny)', f'url(#ny-{k})')
                    o.append(f'<figure class="f-{k}"><div class="fw">{s}</div><figcaption><b>{c}.</b> {inl(cap, L)}</figcaption></figure>')
                elif cap:
                    st['tab'] += 1
                    c = f'{st["tab"]}. {U["tab"]}' if L == 'hu' else f'{U["tab"]} {st["tab"]}'
                    o.append(f'<figure class="tb"><figcaption><b>{c}.</b> {inl(cap, L)}</figcaption>{special(k, L)}</figure>')
                else:
                    o.append(special(k, L))
            else:
                o.append(f'<p{"" if prev == "p" else " class=" + chr(34) + "f" + chr(34)}>{inl(x, L)}</p>')
                prev = 'p'
                continue
            prev = ''
        flush()
        close()
    return '\n'.join(o), toc


BASE = open(H + '/konyv.css', encoding='utf-8').read()
PRINT = open(H + '/nyomtatas.css', encoding='utf-8').read()
WEB = open(H + '/kepernyo.css', encoding='utf-8').read()


def toc_html(toc, L, pages):
    o = f'<nav class="toc" id="toc"><h2>{D.UI[L]["toc"]}</h2><ol>'
    for k, i, lab, t in toc:
        pg = f'<span class="pg">{pages.get(i, "")}</span>' if pages is not None else ''
        if k == 'p':
            o += f'<li class="tp"><a href="#{i}"><span class="tl">{(lab + ": ") if lab else ""}{html.escape(t, quote=False)}</span>{pg}</a></li>'
        else:
            o += f'<li class="t{k}"><a href="#{i}"><span class="tn">{lab}</span><span class="tl">{html.escape(t, quote=False)}</span>{pg}</a></li>'
    return o + '</ol></nav>'


def print_html(L, pages, blank, tight):
    body, toc = build(L)
    for i, k in ((i, k) for i, k in tight.items() if k > 0):
        body = re.sub(rf'<section class="ch([^"]*)" id="{i}"', rf'<section class="ch\1 t{k}" id="{i}"', body)
    U, (t, s, a) = D.UI[L], A.TITLE[L]
    pl = '<div class="plain"></div>'
    fr = (
        f'<div class="full">{A.cover(L)}</div><div class="full">{A.endpaper(True, 0)}</div><div class="full">{A.endpaper(True, 1)}</div>'
        f'<div class="plain cap"><p>{inl(U["e1"], L)}</p></div>'
        f'<div class="plain title"><p class="ta">{a}</p><h1>{html.escape(typo(t, L))}</h1><p class="ts">{html.escape(typo(s, L))}</p></div>'
        f'<div class="plain imp">' + ''.join(f'<p>{inl(x, L)}</p>' for x in U['imp']) + '</div>'
    )
    en = (
        f'<div class="plain cap"><p>{inl(U["e2"], L)}</p></div>'
        + pl * blank
        + f'<div class="full">{A.endpaper(False, 0)}</div><div class="full">{A.endpaper(False, 1)}</div>'
        f'<div class="full back"><p class="b1">{inl(U["back"][0], L)}</p><p>{inl(U["back"][1], L)}</p><p>{inl(U["back"][2], L)}</p><p class="b2">{a}</p></div>'
    )
    return (
        f'<!DOCTYPE html>\n<html lang="{L}"><head><meta charset="utf-8"><title>{html.escape(typo(t, L))}</title><style>{BASE}{PRINT}</style></head><body>'
        f'{fr}{toc_html(toc, L, pages)}{body}{en}</body></html>'
    ), toc


def web_html(L):
    body, toc = build(L, True)
    U, (t, s, a) = D.UI[L], A.TITLE[L]
    spread = '<div class="spread" aria-hidden="true">{}{}</div>'
    return (
        f'<!DOCTYPE html>\n<html lang="{L}">\n<head>\n<meta charset="utf-8">\n<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">\n'
        f'<meta name="color-scheme" content="light">\n<title>{html.escape(typo(t, L))}</title>\n<style>{BASE}{WEB}</style>\n</head>\n<body>\n'
        f'<a class="skip" href="#toc">{U["skip"]}</a>\n<header class="cov">{A.cover(L)}</header>\n{spread.format(A.endpaper(True, 0), A.endpaper(True, 1))}\n<main>\n'
        f'<div class="title"><p class="ta">{a}</p><h1>{html.escape(typo(t, L))}</h1><p class="ts">{html.escape(typo(s, L))}</p></div>\n<div class="imp">'
        + ''.join(f'<p>{inl(x, L)}</p>' for x in U['imp'])
        + f'</div>\n{toc_html(toc, L, None)}\n{body}\n</main>\n{spread.format(A.endpaper(False, 0), A.endpaper(False, 1))}\n<a class="up" href="#toc">{U["toc"]}</a>\n</body>\n</html>\n'
    )


def dests(pdf):
    r = subprocess.run(['pdfinfo', '-dests', pdf], capture_output=True, text=True, check=True).stdout
    return {m[2]: int(m[1]) for m in re.finditer(r'^\s*(\d+)\s+\[.*?\]\s+"([^"]+)"', r, re.M)}


def runts(pdf, L, d, tight):
    """Fejezetek, amelyek utolso oldalan alig par sor all: szorosabb szedest kernek."""
    tx = subprocess.run(['pdftotext', '-layout', pdf, '-'], capture_output=True, text=True, check=True).stdout.split('\f')
    ids = [i for k, i, _l, _t in build(L)[1]]
    out = dict(tight)
    for a, b in zip(ids, ids[1:] + [None], strict=False):
        if not re.match(r'[cx]\d', a) or a not in d or not b or b not in d or d[b] - d[a] < 2:
            continue
        n = len([x for x in tx[d[b] - 2].split('\n') if x.strip()]) - 1
        if 0 < n <= 8 and tight.get(a, 0) >= 0:
            # ha a legszorosabb szedes sem segit, maradjon a laza
            out[a] = tight.get(a, 0) + 1 if tight.get(a, 0) < 4 else -1
    return out


def npages(pdf):
    return int(re.search(r'Pages:\s+(\d+)', subprocess.run(['pdfinfo', pdf], capture_output=True, text=True, check=True).stdout)[1])


def main():
    os.makedirs(OUT, exist_ok=True)
    tmp = sys.argv[1] if len(sys.argv) > 1 else R + '/04_abrak'
    state = {L: ({}, 0, {}) for L in A.LANGS}
    for turn in range(1, 10):
        for L in A.LANGS:
            open(f'{tmp}/{L}.html', 'w', encoding='utf-8').write(print_html(L, *state[L])[0])
        subprocess.run(['node', H + '/09_pdf.mjs', tmp, *A.LANGS], check=True)
        new = {}
        for L in A.LANGS:
            n, bl = npages(f'{tmp}/{L}.pdf'), state[L][1]
            ds = dests(f'{tmp}/{L}.pdf')
            tg = runts(f'{tmp}/{L}.pdf', L, ds, state[L][2]) if turn < 7 else state[L][2]
            new[L] = (ds, bl if n % 2 == 0 else 1 - bl, tg)
            print(turn, L, n, 'oldal', tg, flush=True)
        if new == state:
            break
        state = new
    for L in A.LANGS:
        os.replace(f'{tmp}/{L}.pdf', f'{OUT}/{FILES[L]}.pdf')
        open(f'{OUT}/{FILES[L]}.html', 'w', encoding='utf-8').write(web_html(L))


if __name__ == '__main__':
    main()
