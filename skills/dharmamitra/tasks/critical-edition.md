<!-- Generated from .claude/commands/critical-edition.md by tools/opencode-skill/build.py. Edit that file and rebuild; do not edit here. -->

# Task: critical-edition

Run a full philological pass on a passage — retrieve cross-language parallels, compare witnesses, surface variant readings and possible emendations, write a critical apparatus to output/critical-editions/.

**Input:** `<path under sources/, pasted anchor text, or segmentnr>`

> How to read this file (paths, "delegate", `<request>`): see *Reading the task and procedure files* in SKILL.md.

Drive a philology workflow.

1. If `<request>` is a path, read the file and identify which canon language(s) the anchor is in. If it's a `segmentnr`, do a direct lookup via the **corpus-searcher** procedure (`~/.config/opencode/skills/dharmamitra/procedures/corpus-searcher.md`) first to retrieve the anchor text. If it's pasted text, use it as-is.

2. Delegate to the **philologist** procedure (`~/.config/opencode/skills/dharmamitra/procedures/philologist.md`). It will:
   - Retrieve parallels via `/primary/` (`semantic`, `filter_source_language: "all"`, `max_depth: 30`, `do_ranking: false`, `--trim`).
   - Triage hits: canonical text vs. commentary citation vs. parallel passage.
   - Compare each witness against the anchor; surface variant readings, possible emendations, lacunae.
   - Drill into suspect words with follow-up `regular` searches when needed.
   - Write the apparatus to `output/critical-editions/<work>.md`.

3. Report back: how many parallels found, how many variants surfaced, how many emendations proposed, file path written.

Caveat: any metrical argument must be marked `meter unverified` unless the assistant is confident scanning the relevant verse form.
