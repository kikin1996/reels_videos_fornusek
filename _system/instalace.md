# Instalace na Macu (Apple Silicon M1–M4)
Vyzkoušeno na Apple M4 Pro, Python 3.12. Všechny příkazy se píšou do aplikace **Terminál**.

## 1) Nástroje
Pokud na Macu ještě není Homebrew, nainstaluj ho podle https://brew.sh. Pak:

```bash
brew install git ffmpeg uv node
```
`node` je potřeba jen pro skill `hyperframes` (speciální grafika navíc), systém bez něj funguje.

## 2) Claude Code
Podle https://claude.com/claude-code (potřeba je předplatné Claude Pro nebo Max).

## 3) Stažení systému a Python prostředí
```bash
cd ~/Documents
git clone <adresa-repozitare> talking-head-reels
cd talking-head-reels
uv venv --python 3.12 .venv
uv pip install --python .venv/bin/python torch torchvision numpy scipy opencv-python skia-python uharfbuzz soundfile faster-whisper
```

## 4) Maskování postavy (RobustVideoMatting, ~100 MB)
```bash
mkdir -p ~/AI-video-tools && cd ~/AI-video-tools
git clone --depth 1 https://github.com/PeterL1n/RobustVideoMatting.git
curl -L -o RobustVideoMatting/rvm_resnet50.pth https://github.com/PeterL1n/RobustVideoMatting/releases/download/v1.0.0/rvm_resnet50.pth
```
Maskování běží na grafice Macu (mps), přepis řeči na procesoru.

## Poznámky
- **Písma** Poppins, Inter a DM Serif Text (licence OFL) jsou už v `_system/fonty/`.
- **Model pro přepis** (faster-whisper `large-v3-turbo`, ~1,6 GB) se stáhne sám při prvním přepisu. Jiný model: proměnná `REEL_WHISPER` (např. `medium`).
- **Hudba a zvuky** (`_system/hudba/`, `_system/sfx/`) nejsou v gitu kvůli licencím. Zvukové efekty jsou soubory `.wav` ve složce `_system/sfx/` (key-press, click-soft, whoosh_soft1-3, whoosh_fast, click, hit_low, impact-bass-1, whoosh_pan, whoosh-short, sparkle, shutter…), hudba ve `_system/hudba/`. Bez nich je video bez hudby a efektů.
- Jinde než v `~/AI-video-tools`: nastavit proměnnou `AI_VIDEO_TOOLS`.
