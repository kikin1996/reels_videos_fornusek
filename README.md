# Talking head reels

Nahraješ surová videa, kde mluvíš do kamery. Systém z nich udělá hotový svislý reel 9:16: vystřihne pauzy a přeřeky, přidá titulky, motion grafiku a zvukové efekty. Výsledek si doděláš v CapCutu.

Všechno dělá Claude Code. Ty jen schvaluješ v okně prohlížeče (studio).

**Přehled celého systému** (styly, katalog grafiky, skilly, co je kde): po stažení otevři [PREHLED.html](PREHLED.html) v prohlížeči.

## Inspirace: 5 stylů grafiky
Stejný text v každém stylu, jen kreslené scény, karty a přechody (hlas je syntetický). Ve skutečném videu je mezi nimi mluvčí. Celá videa jsou ve složce [inspirace/](inspirace/).

| Čistá typografie | Papírová koláž | Neon | Luxusní sklo | Plakát |
|:-:|:-:|:-:|:-:|:-:|
| ![typo](inspirace/typo.gif) | ![kolaz](inspirace/kolaz.gif) | ![neon](inspirace/neon.gif) | ![luxe](inspirace/luxe.gif) | ![plakat](inspirace/plakat.gif) |

Dalších **13 stylů od jiných tvůrců z YouTube** (se snímky a rozborem) je v [PREHLED.html](PREHLED.html) a ve studiu v záložce Uložené styly. Podle nich Claude postaví nový styl pro tvoje video. Snímky jsou jen pro inspiraci, nepublikovat.

Každý styl jde zkombinovat s libovolnou ze 6 barevných palet (zlatá, vínová, lesní, korálová, fialová, černá) nebo s vlastními barvami.

## Instalace (jednou)
Postup je v [_system/instalace.md](_system/instalace.md). Trvá zhruba 20 minut.

## Jak udělat video

1. **Založ složku projektu.** V Terminálu ve složce systému spusť `claude` a napiš:
   > Založ nový projekt kava-tipy

   Vznikne složka `kava-tipy/` s podsložkami.
2. **Nahraj videa** do `kava-tipy/raw footage/`. Klidně víc pokusů za sebou, systém si vybere ty dobré.
3. **Vyplň `kava-tipy/zadani.txt`** (nepovinné, ale pomůže): kdo mluví, téma, výzva na konci, čísla a jména, která musí sedět.
4. Volitelně: do `fotky/` dej logo nebo produkt, do `broll/` vlastní záběry, do `reference/` video, jehož styl se ti líbí.
5. **Napiš Claudovi:**
   > /reel kava-tipy

   Můžeš přidat poznámky, třeba `/reel kava-tipy dobrý je druhý pokus, logo dej na konec`.
6. **Studio** se otevře v prohlížeči. Postupně tam schválíš:
   - **Střih**: co zůstalo a co vypadlo
   - **Styl**: vzhled a barvy grafiky
   - **Storyboard**: co bude kdy na obrazovce
   - **Video**: hotový náhled, sem píšeš poznámky k času
   - **Zvuky**: efekty můžeš ztlumit nebo vypnout
7. Po schválení videa se vyrenderuje finální verze.

## Výstup a CapCut
Ve složce projektu `vystup/`:

| Soubor | Co s ním |
|---|---|
| `nahled.mp4` | **Hotové video** se vším. Stačí ho dát do CapCutu, doladit barvy, případně hudbu, a exportovat. |
| `capcut/zaklad.mov` | Sestříhaný obraz bez grafiky. Hlavní stopa, když chceš grafiku upravovat. |
| `capcut/grafika_alpha.mov` | Jen grafika s průhledností. Dej ji do CapCutu na stopu **nad** `zaklad.mov`. |
| `capcut/hlas.wav`, `sfx.wav`, `hudba.wav` | Zvuk rozdělený na stopy, každou můžeš ztlumit zvlášť. |

Když dáš do CapCutu vrstvy, nepoužívej k nim zároveň `nahled.mp4`, jinak bude grafika i zvuk dvakrát.

## Co říct Claudovi
- „dej /jmenovka na začátek: Jana Nováková, výživová poradkyně“: pojmenované grafiky jsou v [KATALOG.md](KATALOG.md)
- „udělej druhou variantu hooku“, „udělej verzi v červené“
- „rovnou“: přeskočí schvalování ve studiu
- „ulož tenhle styl jako šablonu“: příští video bude vypadat stejně

## Pravidla systému
- Barvy záběrů nemění, ty ladíš v CapCutu.
- Čísla, ceny, jména a názvy bere jen z toho, co řekneš, nebo ze `zadani.txt`. Nic si nevymýšlí.
- Originální videa nikdy nepřepisuje.
- Projekty, videa, hudba a zvuky se do gitu nenahrávají.
