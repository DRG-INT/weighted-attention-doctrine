# A súlyozott figyelem doktrínája (UNICAGD 289X)

The Doctrine of Weighted Attention · La doctrine de l'attention pondérée

- [Magyar PDF](01_konyvek/A-sulyozott-figyelem-doktrinaja.pdf)
- [English PDF](01_konyvek/The-Doctrine-of-Weighted-Attention.pdf)
- [PDF français](01_konyvek/La-doctrine-de-l-attention-ponderee.pdf)

A kész könyvek a `01_konyvek` mappában vannak, nyelvenként egy PDF (A5, borítóval és előzékkel) és egy HTML (iPadre, telefonra, internet nélkül is működik).

| Mappa | Tartalom |
|---|---|
| `01_konyvek` | A három kötet |
| `02_kutatas` | Webes források jegyzéke és lenyomata, számítások |
| `03_forras` | A teljes szöveg három nyelven, a két matematikai fájl másolata |
| `04_abrak` | Borítók, előzékek és ábrák SVG-ben |
| `05_scriptek` | Az építő-, számító- és ellenőrző programok |

A kutatáshoz letöltött idegen szövegek nincsenek a repóban, csak a webes források jegyzéke.

## Újraépítés

```
cd 05_scriptek
python3 06_abrak.py
PLAYWRIGHT_DIR=<mappa, ahol a playwright telepítve van> python3 08_konyv.py <ideiglenes mappa>
python3 10_ellenorzes.py
```

Kell hozzá Python 3, Node a Playwright csomaggal, valamint a `pdfinfo` és a `pdftotext`. Az eredeti 289X-csomagnak a `/Volumes/_ARCHIVE` köteten elérhetőnek kell lennie.
