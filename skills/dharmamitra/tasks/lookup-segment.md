<!-- Generated from .claude/commands/lookup-segment.md by tools/opencode-skill/build.py. Edit that file and rebuild; do not edit here. -->

# Task: lookup-segment

Fetch a single canonical passage by its DharmaMitra segmentnr (e.g. BO_K01_D0006:42b-3).

**Input:** `<segmentnr>`

> How to read this file (paths, "delegate", `<request>`): see *Reading the task and procedure files* in SKILL.md.

Call the **corpus-searcher** procedure (`~/.config/opencode/skills/dharmamitra/procedures/corpus-searcher.md`) with a direct lookup:

```bash
bash ~/.config/opencode/skills/dharmamitra/scripts/primary-search.sh --trim <<JSON
{
  "search_input": "<request>",
  "source_filters": { "segmentnr": "<request>" }
}
JSON
```

Return the hit's title, text, summary, and `src_link` verbatim. Note: this returns the matched segment only, not adjacent context. If the user wants surrounding passages, point them at the `src_link` — the reading room has navigation.
