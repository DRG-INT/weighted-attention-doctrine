# UNICAGD_289X — matematikai teljességi audit

## Rövid eredmény

A matematikailag releváns forráságak és a korábbi képletjegyzék egyesítve lettek a `UNICAGD_289X_math_complete.json` fájlban. A teljes eredeti JSON is be van ágyazva, ezért a forrásmezők nem vesznek el.

**Fontos különbség:** a forráslefedettség teljessége nem ugyanaz, mint a végrehajtható matematikai specifikáció teljessége. A forrás több algoritmust megnevez, de nem definiálja teljesen például a projekciós operátort, az EIG-költségfüggvényt, a 12 metrika transzformációját és a görbületugrás küszöbét. Ezeket nem lehet hitelesen „100%-osra” kitalálni.

## Automatizált ellenőrzések

- **PASS** `source_json_parses`
- **PASS** `category_weights_total_100000` — actual=100000, expected=100000
- **PASS** `all_category_domain_sums_match`
- **PASS** `all_explicit_leaf_sums_match`
- **PASS** `prior_sum_is_one` — actual=1.0, expected=1.0
- **PASS** `all_priors_match_weight_normalization`
- **PASS** `cube7_has_seven_axes` — actual=7, expected=7
- **PASS** `cube4_has_four_axes` — actual=4, expected=4
- **PASS** `metric_space_has_12_metrics`
- **PASS** `matrix_ranges_well_formed`
- **PASS** `tile_is_128_by_128` — actual=[128, 128], expected=[128, 128]
- **PASS** `prior_count_matches_weighted_domains`

## Lefedett területek

- Kategória- és domain-súlyok, levélösszegek, priorsúlyok.
- Bizonyítékminőségi vektor és a projekciós operátor.
- Állapotvektor és pályakülönbség.
- 4D gyűjtési kocka és 7D globális kocka, tengelyleképezés.
- 12 dimenziós metrikasík.
- Adaptív időfelbontás és időbucket-mezők.
- Mátrixméretek, 128×128 blokk/csempe, CSR-index-invariánsok és ellenőrzőösszeg.
- Visszacsatolási ciklus, feladatoptimalizálás és ellenponti pályák.
- Topológiai és kompatibilitási rendezési formalizálások.
- Jelmagyarázat, forrásleltár és megoldatlan definíciók.

## Nyitott definíciók

A teljes lista a JSON `unresolved_source_definitions` mezőjében található. A legfontosabbak:

1. `P` projekciós operátor konkrét algoritmusa.
2. EIG és költségfüggvény teljes valószínűségi/optimalizálási modellje.
3. Időbucket-határok, időzóna- és naptárszabályok.
4. A 12 metrika tartománya, mértékegysége és `log_` transzformációja.
5. `X=(D,S,T,C,A1…A12)` komponenseinek adattípusa és szemantikája.
6. Görbületugrás-küszöb és riasztási szabály.
7. Ellenponti oksági hatás becslésének azonosítási feltételei.
8. Envelope-rendezés és a hivatkozási gráf tényleges éleinek ellenőrzése.
9. Bináris payload-formátumok teljes szerződése.
10. A PB/proto/manifest/signature/integrity csomag kriptográfiai ellenőrzése.

## Ellenőrzési korlátok

- A matematikai ellenőrzések a forrás JSON-ban található numerikus mezőkre futottak.
- Ez a futás nem hajt végre UNICAGD-runtime-ot.
- Nem igazolja a kriptográfiai aláírást vagy a külső futtatókörnyezet állapotát.
- A javasolt képletek `PROPOSED_FORMALIZATION` státuszt kapnak, és nem jelennek meg eredeti forrásképletként.

## Forrásazonosító

- Fájl: `UNICAGD_289X(20261028-115432).json`
- SHA-256: `d6aa6c8e71c10e24f12760aa37351963d89f8394a23a6aac74e982e44bdde137`
- Rekurzívan megszámolt JSON-objektumok (dict-ek): 254
