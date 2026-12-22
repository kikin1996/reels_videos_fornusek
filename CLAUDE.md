# Agent: střih talking head reels
Svislá videa 9:16, kde jeden člověk mluví do kamery. Uživatelka nahraje surová videa (RAW), systém je sestříhá a přidá motion grafiku, titulky a zvuky. Mluví česky a video dodělává v **CapCutu**. Pravidla stylu: [STYL.md](STYL.md). Pojmenované grafiky a přechody (uživatelka říká „dej /název sem“): [KATALOG.md](KATALOG.md). Návod pro člověka: [README.md](README.md).
Nahrávat do gitu jen na pokyn uživatelky.

## Postup
Kroky: příprava → hrubý střih → styl a barvy → storyboard → video a poznámky → zvuk → finální render. Uživatelka všechno schvaluje v jednom okně prohlížeče (**studio**, `_system/studio.py`). Změny patří co nejdřív: střih a storyboard se schvalují před renderem.

Složku projektu založí `_system/novy.py <název>`. Je v kořeni agenta a obsahuje `raw footage/`, volitelně `reference/`, `broll/`, `fotky/` (logo, produkt, ukázky) a `zadani.txt` (vzor v [_system/zadani_vzor.txt](_system/zadani_vzor.txt): kdo mluví, obor, klient, fakta, jazyk). Vše dělá skill `/reel <složka>` (.claude/skills/reel/SKILL.md).
Když uživatelka jen nahraje videa do nové složky v kořeni agenta (bez `raw footage/`), přesuň je do `raw footage/` a chybějící složky a `zadani.txt` doplň přes `novy.py`. Když `zadani.txt` není vyplněné, zjisti z řeči, kdo mluví a o čem, a nejasnosti se zeptej.
**Schvalování před renderem: ZAPNUTO** (střih a storyboard ve studiu; vypnout, až to uživatelka řekne). Původní stránka s texty `_system/navrh.py` se otevírá ze storyboardu tlačítkem „Doladit texty podrobně“.
Příkaz: `/reel <složka> [poznámky]`.

## Prostředí (Mac)
- Python s knihovnami je v `.venv` v kořeni agenta (`.venv/bin/python`), instalace: [_system/instalace.md](_system/instalace.md). Cesty jsou v `_system/cesty.py`.
- Maskování postavy: RobustVideoMatting v `~/AI-video-tools/RobustVideoMatting` (jinde: proměnná `AI_VIDEO_TOOLS`). Přepis: faster-whisper (`_system/prepis.py`).
- Písma Poppins, Inter a DM Serif Text (OFL) jsou v `_system/fonty/`, model detekce obličeje (YuNet, MIT) v `_system/modely/`.
- Hudba (`_system/hudba/`) a zvuky (`_system/sfx/`) nejsou v gitu. Když chybí, video je bez hudby a chybějící vrstvy zvuků se vynechají.
- Další skilly v `.claude/skills/`: `hyperframes` (grafika, kterou engine neumí; potřebuje Node.js), `b-roll` (stock záběry, jen se souhlasem), ostatní jen na výslovné přání.

## Pravidla
- RGB rozklad jen na výslovné přání.
- Orbit jen na výslovné přání. Odpočet čísel (Count) jen na celoobrazových kartách (styl inspirace) nebo na přání.
- Barvy záběrů neměnit, barvy ladí uživatelka v CapCutu.
- Originály nikdy nepřepisovat.
- Fakta (čísla, ceny, jména, názvy firem, adresy) jen z řeči nebo `zadani.txt`, nikdy nevymýšlet.
- Render se dělí na úseky a ukládá v `.cache/useky` (`_system/beaty.py`): po změně se počítají jen dotčené úseky.
- Výstup: `vystup/nahled.mp4` = **hotové video** (stačí ho dát do CapCutu). Ve `vystup/capcut/` jsou vrstvy pro úpravy: `zaklad.mov` (sestříhaný obraz bez grafiky), `grafika_alpha.mov` (grafika s průhledností, dát nad základ) a 3 zvukové stopy `hlas.wav`, `sfx.wav`, `hudba.wav`.
- Hudba v `_system/hudba` je jen pracovní, před publikací ověřit licenci.
