# DharmaMitra skills

Agent skills for working with Buddhist texts in Tibetan, Sanskrit, Chinese and Pali: translation, critical-edition work, intertextuality research and OCR of scans. No DharmaMitra account or API key is needed.

**Illustrated how-to (what the skill does, how to add it on Mac and Windows):**
https://dharmamitra.github.io/dharmamitra-skills/

## What is here

| Path | What it is |
| --- | --- |
| [`skills/dharmamitra/`](skills/dharmamitra/) | The DharmaMitra skill: translation, parallels, critical editions, intertextuality, and OCR of scans through DharmaMitra's server, all through the public DharmaMitra and DharmaNexus APIs. See its [README](skills/dharmamitra/README.md) for what to ask and where files go. |
| [`skills/dharmamitra-local-ocr/`](skills/dharmamitra-local-ocr/) | OCR on your own computer, nothing uploaded: BDRC's Yigdzin 1 for Tibetan and MITRA Sanskrit OCR for Sanskrit. Downloads each model once (about 1.5 GB). See its [README](skills/dharmamitra-local-ocr/README.md). |
| [`docs/index.html`](docs/index.html) | The how-to page, served at the link above. |
| [`docs/dharmamitra.zip`](docs/dharmamitra.zip), [`docs/dharmamitra-local-ocr.zip`](docs/dharmamitra-local-ocr.zip) | The two skill folders as zips, the downloads the how-to page links to. |

## Quick install

Download [`dharmamitra.zip`](https://dharmamitra.github.io/dharmamitra-skills/dharmamitra.zip), unzip it into a folder named `dharmamitra`, and copy that folder into the skills folder of your global OpenCode config. Or from a clone of this repository:

```bash
mkdir -p ~/.config/opencode/skills
cp -R skills/dharmamitra ~/.config/opencode/skills/
```

You should now have `~/.config/opencode/skills/dharmamitra/SKILL.md`. Restart OpenCode. The local OCR skill is added the same way, from [`dharmamitra-local-ocr.zip`](https://dharmamitra.github.io/dharmamitra-skills/dharmamitra-local-ocr.zip) or `skills/dharmamitra-local-ocr`; it also needs [uv](https://docs.astral.sh/uv/) and, for Sanskrit, llama.cpp.

Requirements: `bash`, `curl`, `python3` and `jq`. Optional, for .docx, .pdf and .epub reference files: `pandoc` and `poppler`.

## Source

`skills/dharmamitra` is generated from the [DharmaMitra Agent Starterpack](https://github.com/dharmamitra/dharmamitra-claude-code-agent) by `tools/opencode-skill/build.py`. Change the source there and rebuild; do not edit the generated files here. `skills/dharmamitra-local-ocr` is written here; after changing it, rebuild `docs/dharmamitra-local-ocr.zip`.
