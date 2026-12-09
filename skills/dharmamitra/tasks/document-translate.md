<!-- Generated from .claude/commands/document-translate.md by tools/opencode-skill/build.py. Edit that file and rebuild; do not edit here. -->

# Task: document-translate

Scholarly translation of a whole document (Tibetan, Sanskrit or Chinese) by the session's own model, with document context carried between chunks, a growing project glossary, analysis before rendering, 3 + 3 research calls per chunk, completeness checks, independent review and uncertainty markers.

**Input:** `<path under sources/> [references/<work>/] [--engine gemini]`

> How to read this file (paths, "delegate", `<request>`): see *Reading the task and procedure files* in SKILL.md.

First, show the user the Gemini notice from `~/.config/opencode/skills/dharmamitra/procedures/document-translator.md` (Gemini 3.8 Flash gives better results;
set `GEMINI_API_KEY` and add `--engine gemini`). If `--engine gemini` was given but `GEMINI_API_KEY` is not set,
say so and ask whether to continue with the session's own model.

Run the document-translation recipe: the agent running this session translates, chunk by chunk,
with document context, and DharmaMitra's public APIs are its research tools.

1. Resolve the source as in `/translate` (a path, pasted text, or a work name under `sources/`).
   Determine the source language and the work name.

2. Look for project inputs in `references/<work>/`, or in `references/` if there is no work
   folder: `glossary.md`, `conventions.md`, `prior-translations/`, `commentaries/`, an outline.
   Binary files (.docx, .pdf) go to the **reference-reader** procedure (`~/.config/opencode/skills/dharmamitra/procedures/reference-reader.md`) first.

3. Delegate to the **document-translator** procedure (`~/.config/opencode/skills/dharmamitra/procedures/document-translator.md`). It sets up `output/documents/<work>/`
   (glossary, conventions, `work/` files) and translates chunk by chunk, following
   `~/.config/opencode/skills/dharmamitra/procedures/document-translator.md`. It checkpoints every 10 chunks.

4. When the run finishes or pauses, summarise: chunks done / total, the files written, new
   glossary terms, and the chunks with the lowest confidence that a human should read first
   (from `summary.md`).

For a single paragraph without document context, `/research-translate` is the lighter recipe.
