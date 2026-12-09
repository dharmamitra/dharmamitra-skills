# DharmaMitra local OCR

An agent skill that runs OCR for Tibetan and Sanskrit scans on your own computer. Nothing is uploaded; each model is downloaded once (about 1.5 GB).

| Model | Reads |
| --- | --- |
| Yigdzin 1 ([BDRC/tibetan-ocr](https://huggingface.co/BDRC/tibetan-ocr)) | Tibetan: pecha, modern print, manuscripts; dbu can and dbu med |
| MITRA Sanskrit OCR ([buddhist-nlp/mitra-sanskrit-ocr](https://huggingface.co/buddhist-nlp/mitra-sanskrit-ocr)) | printed Sanskrit in Devanagari or IAST |

## Install

Copy this folder (`dharmamitra-local-ocr`, the one that holds `SKILL.md`) into your skills folder:

```bash
mkdir -p ~/.config/opencode/skills
cp -R dharmamitra-local-ocr ~/.config/opencode/skills/
```

For Claude Code the folder is `~/.claude/skills/`. Restart the tool.

You need [uv](https://docs.astral.sh/uv/) (it installs the Python packages by itself) and, for Sanskrit, llama.cpp (`brew install llama.cpp` on macOS). A Mac with Apple Silicon or a computer with an NVIDIA GPU is recommended; without one a page takes a minute or more.

## What to ask

- "OCR `scans/pecha.pdf` on my computer"
- "Transcribe this folder of Sanskrit page images locally, pages 12 to 340"
- "Can my laptop run the Tibetan OCR model?"

The agent checks the machine, downloads the model, reads a few pages as a test, shows you the result, and then reads the rest into `sources/`. A run that stops goes on where it was.

## Without an agent

```bash
uv run scripts/doctor.py
uv run scripts/ocr_tibetan.py pecha.pdf --out mytext.bo.txt --limit 3
uv run scripts/ocr_sanskrit.py edition.pdf --out edition.sa.txt
```

Tested on Apple Silicon. Licences: Yigdzin 1 is Apache-2.0; MITRA Sanskrit OCR is under the modified OpenRAIL-M licence of Surya OCR 2 (free for research and personal use). See `SKILL.md`.
