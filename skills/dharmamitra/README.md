<!-- Generated from tools/opencode-skill/README.template.md by tools/opencode-skill/build.py. Edit that file and rebuild; do not edit here. -->

# DharmaMitra skill for OpenCode

An [agent skill](https://opencode.ai/docs/skills) that gives OpenCode what the DharmaMitra Agent Starterpack gives Claude Code: translation, critical-edition work, intertextuality research and OCR of scans on Tibetan, Sanskrit, Chinese and Pali Buddhist texts, through the public DharmaMitra and DharmaNexus APIs. No DharmaMitra account or API key is needed.

You install it once, globally. After that it is available in whichever folder you start OpenCode in.

## Install

Copy this folder (`dharmamitra`, the one that holds `SKILL.md`) into the skills folder of your global OpenCode config:

```bash
mkdir -p ~/.config/opencode/skills
cp -R dharmamitra ~/.config/opencode/skills/
```

You should now have `~/.config/opencode/skills/dharmamitra/SKILL.md`. Restart OpenCode.

Requirements: `bash`, `curl`, `python3` and `jq` (`brew install jq` / `apt install jq`). Optional, for .docx, .pdf and .epub reference files: `pandoc` and `poppler` (`brew install pandoc poppler`).

## What to ask

Start OpenCode in the folder where your texts are, and ask in plain words:

| You say | What happens |
| --- | --- |
| "Translate `sources/vajracchedika` with DharmaMitra" | Multi-witness translation through the `cat-translate` API, chunk by chunk, into `output/translations/` |
| "Translate `sources/mytext.bo.txt` yourself, researching each paragraph" | The model translates; DharmaMitra's search and the MITRA dictionary are its research tools |
| "Do a scholarly document translation of `sources/mytext.bo.txt`" | Whole-document procedure with glossary, checks, review and footnotes, into `output/documents/` |
| "OCR `scans/mytext.pdf`" | DharmaMitra's OCR server reads the scan (Tibetan pecha, modern print and dbu med; Sanskrit and other Indic scripts) into `sources/`, ready to translate |
| "Find parallels for this passage: …" | Search of the canonical corpus by meaning or exact wording |
| "Build a critical apparatus for `sources/passage.sa.txt`" | Parallels, variant readings and proposed emendations, into `output/critical-editions/` |
| "Map the intertextuality of Yaśomitra's Abhidharmakośa commentary" | Which texts share material with it and how much, into `output/intertextuality/` |

For translations, put source texts under `sources/` with a language suffix (`vajracchedika.sa.txt`, `vajracchedika.bo.txt`) and your glossaries, style guides or earlier translations under `references/`. Pasting a passage into the chat works too.

To have Gemini do the research and translation in the two research recipes, set `GEMINI_API_KEY` and say "use the Gemini engine".

## Where files go

- **Your texts and the results** stay in the folder you started OpenCode in: `sources/`, `references/`, `output/`.
- **The skill's cache** is `~/.config/opencode/skills/dharmamitra/data/`: a local index of the DharmaNexus corpus map, built on first use, and the per-paragraph research budgets. You can delete it at any time.

## If OpenCode keeps asking for permission

The skill's scripts and instructions live outside your project folder. OpenCode V1 asks before a tool touches a path outside the folder it was started in. To allow this skill's folder once and for all, add this to `~/.config/opencode/opencode.json`:

```json
{
  "$schema": "https://opencode.ai/config.json",
  "permission": {
    "external_directory": {
      "~/.config/opencode/skills/dharmamitra/**": "allow"
    }
  }
}
```

OpenCode V2 allows outside paths unless you have added a rule against them. If you have, add an `allow` rule for `~/.config/opencode/skills/dharmamitra/*` to your `permissions` list. See https://opencode.ai/docs/permissions.

## Other locations

This is a standard Agent Skills folder. OpenCode also loads it from `~/.claude/skills/` and `~/.agents/skills/`, and from `.opencode/skills/` inside a project. The instructions spell out the global OpenCode path and tell the agent to substitute the real one if the skill was loaded from somewhere else.

## Updating and removing

To update, replace the folder with a newer copy. Keep `data/` if you want to keep the cache. To remove the skill, delete the folder.

## For maintainers

Every file here is generated from the starter repository (https://github.com/dharmamitra/dharmamitra-claude-code-agent) by `tools/opencode-skill/build.py`: the scripts and example bodies are copied unchanged, and the task and procedure files are the slash commands and subagents with their paths rewritten. Change the source, then rebuild:

```bash
python3 tools/opencode-skill/build.py           # from HEAD
python3 tools/opencode-skill/build.py --check   # exit 1 if this folder is out of date
```
