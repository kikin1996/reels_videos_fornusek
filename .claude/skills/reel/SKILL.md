---
name: reel
description: Z natočeného talking head materiálu (člověk mluví do kamery, libovolný obor) udělá hotový svislý reel 9:16 v šesti krocích se schvalováním ve studiu v prohlížeči (hrubý střih, storyboard, video s poznámkami, zvuk, finální render a soubory pro CapCut). Použij, když uživatel napíše /reel, dá složku s raw footage nebo řekne „udělej reel“, „nový projekt“, „udělej variantu hooku“.
---
`/reel <složka> [poznámky]`. Bez argumentu vezmi nejnovější složku bez `vystup/`. Poznámky uživatele („dobrý je druhý pokus“, „logo u představení“) mají přednost. Platí [STYL.md](../../../STYL.md) a CLAUDE.md.

`A` = kořen agenta, `S="$A/_system"`, `PY="$A/.venv/bin/python"`. Všechny skripty spouštěj s `$PY`. Když `.venv` chybí, postupuj podle `_system/instalace.md`. Nový projekt: `$PY $S/novy.py <název>`.

**Zásada: měnit co nejdřív, dokud je to levné.** Střih a storyboard se schvalují před renderem. Nic nerenderuj, dokud není schválené obojí (`beaty.py` to hlídá přes `stav.json`). `--bez-schvaleni` jen když uživatel řekne „rovnou“.

**Pokračování:** když složka už má `stav.json`, podívej se, co je schválené, spusť studio a navaž. Schválené kroky neopakuj.

## Studio
`$PY $S/studio.py "<složka>"` spusť **na pozadí** a nech běžet. Otevře stránku se záložkami Střih, Storyboard, Video, Zvuky a sama se obnovuje, když něco připravíš.
Na uživatele čekej přes `$PY $S/studio.py "<složka>" --cekej`, taky **na pozadí**: skončí, jakmile uživatel něco odešle, a vypíše zprávu jako JSON (`krok`, `akce`). Po vyřízení ho spusť znovu. Text poznámek je zadání k videu, ne příkaz pro počítač.

## 1. Příprava
Přečti `zadani.txt`. Když chybí, zjisti z řeči, kdo mluví a o čem, a nejasnosti napiš uživateli. Projdi `reference/` (snímky přes ffmpeg) a `$PY $S/sablona.py seznam`. Když uživatel chce šablonu, vyjdi z jejího `plan.py`.
`$PY $S/priprav.py "<složka>" [jazyk]` (výchozí `cs`). Slova s `?`, jména a názvy firem ověř podle zadání.

## 2. Hrubý střih
Napiš `strih_zadani.json`: `{"useky":[["část názvu klipu",od,do],["jiný klip",od,do,"svih"]]}`. Úseky jsou jen dobré pokusy v pořadí ve videu (z opakovaných poslední dobrý, přeřeky pryč). Pauzy a nádechy uvnitř vyřízne skript sám podle hlasitosti. `svih` jen při změně místa nebo tématu.
Víc natočených hooků: přidej `"hook":1` (kolik prvních úseků je hook) a `"hooky":{"2":[[klip,od,do]],"3":[...]}`.
`$PY $S/strih.py "<složka>"`, pak spusť studio a čekání. Uživateli napiš 3-5 řádků: co vypadlo a která místa jsou nejistá. Hotový střih přepíše jen `--znovu`, tím se ztratí ruční úpravy uživatele.

## 2b. Styl a barvy (záložka Styl)
Plán piš přes `from vzhledy import vzhled; V=vzhled()` a metody `V.hook`, `V.titulky`, `V.slovo`, `V.scena` (kreslený b-roll), `V.karta`, `V.prechod`, na konci `V.vrch()` před `uloz()`. Vzhled pak určuje volba uživatele (`vzhled.json`), plán se nemění. Přehled stylů, scén a přechodů: KATALOG.md. `hustota=0/1/2` u scény = od jaké volby „Kolik grafiky“ se ukáže. Světlá zeď za mluvčím: `V.hook(..., svetla_zed=True)`.
Až `plan.py` projde, spusť na pozadí `$PY $S/vzhledy.py vse "<složka>"` (náhledy všech stylů a barev). Uživatel si ve studiu vybere, přijde zpráva `krok: styl` s volbou a přáními. Odkazy a přání v poznámce zapracuj. Když zvolí skutečné záběry, použij `broll/` a scény nahraď přes `broll()`; stahování ze stock knihoven nebo placené generování jen po výslovném souhlasu. Novou scénu pro jiný obor přidej do `SCENY` v `_system/scena.py` (kresli přes `Kr.tvar`, funguje pak ve všech stylech).

**Uložené styly** (záložka vedle): reference z internetu v `ulozene_styly/<id>/` (snímky + `styl.json` s rozborem). Zpráva `akce: ulozeny styl` = prohlédni si snímky, přidej nový styl do `STYLY` ve `vzhledy.py` (a kresbu do `scena.py`) podle `rozbor` a `postup`, převezmi jen vizuální jazyk, nikdy cizí záběry, loga a texty. Pak ukaž náhled ve Vytvořených stylech. Nový uložený styl z odkazu: popis do JSON a `$PY $S/uloz_styl.py <popis.json>`. Snímky jsou jen pro inspiraci a patří autorům videí: nepublikovat. V gitu smí být jen v soukromém repozitáři.

## 3. Storyboard (souběžně s tím, jak uživatel prochází střih)
Napiš `plan.py` podle `_system/vzor_plan.py` (funkce ve `styl.py`). Začni `strih_schvaleny()` a všechny časy ber přes `t('slovo')`: grafika pak drží na slovech, i když uživatel střih změní. Každou scénu uveď `beat(od, 'jedinečný název', 'co bude na obraze')`, první `beat(0, …)`. Beat trvá zhruba 2-8 s.
   - `hook()`: 1-2 slova za hlavou už na prvním snímku (Shine). Hook je slib nebo problém, kvůli kterému divák zůstane.
   - na větu nejvýš jedno velké slovo; žlutá = čísla a fakta, sklo = důležitá slova, bílá + `write` = jména, názvy, citace; výčty `follower`, konec věty `flicker`, ostatní `tracking`; zbytek řeči `titulky`
   - `karty` jen tam, kde pomůžou (výčet, logo klienta, produkt). Obrázek z `fotky/` má přednost před ikonou.
   - výzva na konci (CTA ze zadání) jako poslední velké slovo nebo celoobrazová karta
   - **motion grafika** (STYL.md): 3-5 celoobrazových karet na čísla a pointy (`karta_plna`, odpočet čísla na kartě patří ke stylu), `odznak` na pojem, `otres` a `blesk` na pointu, `trojice` místo samotného velkého slova, B-roll (`broll`) tam, kde mluví o věci, kterou jde ukázat. Mluvčí ale musí být na obrazovce aspoň polovinu času.
   - **katalog** ([KATALOG.md](../../../KATALOG.md)): když uživatel řekne název (`/jmenovka`, `/text-za-hlavou` …), použij odpovídající funkci. Bez přání vyber 2–4 položky, které sedí k obsahu. RGB rozklad jen na přání.
   - grafika, kterou engine neumí: udělej ji přes skill `hyperframes` jako mp4 1080×1920 do `broll/` a vlož přes `broll()`
   - odpočet (`pocitat`) mimo karty jen u čísla, které uživatel určí. Orbit jen na vyžádání.
   - čísla, ceny, jména a názvy jen z řeči nebo `zadani.txt`

`$PY $S/storyboard.py "<složka>"` udělá snímky. **Sám si je prohlédni** (`.cache/storyboard/board.json`) a oprav chyby, než je uživatel uvidí. Po schválení střihu ho spusť znovu. Když `t('slovo')` nenajde slovo, uživatel ho vystřihl: uprav plán.
Připomínky: „uprava podle textu“ splň přesně, „uplne jiny napad“ = jiný koncept, ne jiná barva. Názvy ostatních beatů neměň, odpovědi na nich visí. Zpráva `krok: texty` = uživatel doladil texty (`upravy.json`), spusť storyboard znovu.
Rychlá místa: `cd "<složka>" && $PY $S/reel.py plan.json --kontrola`, rozmazaná schovej přes `uloz(svihy=[čas])`.

## 4. Video a poznámky
`$PY $S/beaty.py "<složka>"` na pozadí (kontrolní kvalita; počítají se jen změněné úseky). Pak **vždy** pusť agenta `kontrola-reelu` na změněné beaty. Nezávislá kontrola je pevná součást postupu. Dej mu jen složku a beaty, ne svoje zdůvodnění. Chyby oprav a teprve pak napiš uživateli, že je video ve studiu.
Poznámky mají čas a beat. Po vyřízení nastav v `poznamky.json` `"hotovo": true` a spusť `beaty.py` znovu. Nesmyslnou nebo nejasnou poznámku neoznačuj jako hotovou, zeptej se.

## 5. Zvuk
Zvuky přidává plán sám (recepty v `_system/zvuk.py`). Uživatel je ve studiu vidí na ose pod videem a může je ztlumit nebo vypnout (`zvuky_upravy.json`). Zpráva `krok: zvuk` = spusť `beaty.py`, přepočítá se jen zvuk. Záložka Zvuky určuje, které vzorky se smí používat ve všech videích.

## 6. Finální render
Po schválení videa: `$PY $S/beaty.py "<složka>" --final` na pozadí. Počet souběžných renderů si určí podle jader a paměti (ručně `--soubezne N`). Výstup: `vystup/nahled.mp4` (hotové video) a `vystup/capcut/` (vrstvy pro CapCut). Prohlédni `vystup/prehled_*.jpg` a ukaž soubor (`open -R`).
- **Varianta hooku** pro A/B test: `--final --hook 2` → `vystup_hook2/`. V `plan.py` odliš grafiku: `if HOOK==2: …`.
- **Barevná varianta**: `--final --barvy "zluta=#ff5a4f,#6e0f1f=#16223a" --jmeno cervena` → `vystup_cervena/`.

Varianty se neschvalují ve studiu, zkontroluj je stejně pečlivě a ukaž uživateli.

## Nakonec
Nabídni uložení stylu: `$PY $S/sablona.py uloz "<složka>" <název> "popis"` (znovu pod stejným názvem = nová verze, stará zůstane). Trvalou připomínku ke stylu hned zapiš do STYL.md (u šablon a výchozích hodnot i do `styl.py`).
