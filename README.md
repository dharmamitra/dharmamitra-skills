# DharmaMitra skills

Agent skills for working with Buddhist texts in Tibetan, Sanskrit, Chinese and Pali: translation, critical-edition work and intertextuality research, through the public DharmaMitra and DharmaNexus APIs. No DharmaMitra account or API key is needed.

**Illustrated how-to (what the skill does, how to add it on Mac and Windows):**
https://dharmamitra.github.io/dharmamitra-skills/

## What is here

| Path | What it is |
| --- | --- |
| [`skills/dharmamitra/`](skills/dharmamitra/) | The DharmaMitra skill for OpenCode: `SKILL.md`, tasks, procedures, scripts and examples. See its [README](skills/dharmamitra/README.md) for what to ask and where files go. |
| [`docs/index.html`](docs/index.html) | The how-to page, served at the link above. |
| [`docs/dharmamitra.zip`](docs/dharmamitra.zip) | The skill folder as a zip, the download the how-to page links to. |

## Quick install

Download [`dharmamitra.zip`](https://dharmamitra.github.io/dharmamitra-skills/dharmamitra.zip), unzip it into a folder named `dharmamitra`, and copy that folder into the skills folder of your global OpenCode config. Or from a clone of this repository:

```bash
mkdir -p ~/.config/opencode/skills
cp -R skills/dharmamitra ~/.config/opencode/skills/
```

You should now have `~/.config/opencode/skills/dharmamitra/SKILL.md`. Restart OpenCode.

Requirements: `bash`, `curl`, `python3` and `jq`. Optional, for .docx, .pdf and .epub reference files: `pandoc` and `poppler`.

## Source

The skill is generated from the [DharmaMitra Agent Starterpack](https://github.com/dharmamitra/dharmamitra-claude-code-agent) by `tools/opencode-skill/build.py`. Change the source there and rebuild; do not edit the generated files here.
