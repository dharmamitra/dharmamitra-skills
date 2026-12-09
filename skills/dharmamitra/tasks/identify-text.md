<!-- Generated from .claude/commands/identify-text.md by tools/opencode-skill/build.py. Edit that file and rebuild; do not edit here. -->

# Task: identify-text

Resolve a human description (title / author / topic) to a DharmaNexus corpus filename, offline, via the local fuzzy matcher. The filename then feeds intertextuality and search queries.

**Input:** `<title / author / description, optionally with a language>`

> How to read this file (paths, "delegate", `<request>`): see *Reading the task and procedure files* in SKILL.md.

Run the local text identifier and report the best candidates:

```bash
python3 ~/.config/opencode/skills/dharmamitra/scripts/identify-text.py "<request>" --top 8 --table
```

- It reads the cached corpus map (`~/.config/opencode/skills/dharmamitra/data/corpus-index.json`) — no network call. Diacritics-insensitive
  (`yasomitra` matches `Yaśomitra`).
- If the user named a language, add `--lang sa|bo|zh|pa` to narrow it.
- If the index is missing or the matcher reports it's stale, note that `bash ~/.config/opencode/skills/dharmamitra/scripts/setup.sh --force`
  rebuilds it.

Present the ranked candidates with `filename`, `displayName`, `collection` / `category`. Point out when
the top hits are a root text vs. its commentary vs. a chapter-split file, so the user picks the right one
before running `/intertextuality` or a search on it.
