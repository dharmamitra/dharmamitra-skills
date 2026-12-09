---
name: dharmamitra
description: Translate, search, research and OCR classical Buddhist texts in Tibetan, Sanskrit, Chinese and Pali with the public DharmaMitra and DharmaNexus APIs. Use when the user wants a canonical passage or a whole text translated (multi-witness machine translation through DharmaMitra's cat-translate, or a scholarly translation the agent writes itself after researching each paragraph with parallel-passage search and the MITRA dictionary); has a scanned PDF or page image of a Tibetan or Sanskrit text and wants it turned into text (OCR through DharmaMitra's server); wants parallels or quotations of a passage found in the Kangyur, Tengyur, Taishō, Pali Nikāyas or Sanskrit editions; wants variant readings, emendations or a critical apparatus; or wants to know how a text relates to the rest of the canon, which works quote, share or rework it, and where its passages travel across collections and languages.
version: 1.1.0
author: DharmaMitra
---

<!-- Generated from tools/opencode-skill/SKILL.template.md and CLAUDE.md by tools/opencode-skill/build.py. Edit those files and rebuild; do not edit here. -->

# DharmaMitra

Work on classical Buddhist texts (Tibetan, Sanskrit, Chinese, Pali) with the public DharmaMitra and DharmaNexus APIs. Three capabilities:

1. **Translation.** Multi-witness machine translation through DharmaMitra's `cat-translate` API, with the user's glossaries and earlier translations threaded in as context. Or a translation you write yourself, after researching each paragraph with parallel-passage search and the MITRA dictionary.
2. **Philology and critical editions.** Cross-language parallel retrieval to surface variant readings, propose emendations and build a critical apparatus around a passage.
3. **Intertextuality.** DharmaNexus's precomputed match layer: which works quote, share or rework a text, and where its passages travel across collections and languages.

A fourth, **OCR**, comes before these when the source is a scan: DharmaMitra's server reads a PDF or page image of Tibetan (pecha, modern print, dbu med) or Sanskrit and other Indic-script print into text.

Your job is to drive the APIs for the user: chunk, thread context, cite exactly, and write structured output to disk.

## Where things are

**This skill's folder** is taken to be the global OpenCode location:

```
~/.config/opencode/skills/dharmamitra/
```

If OpenCode named a different base directory when it loaded this skill, put that in place of this prefix in every path and command, here and in the task and procedure files. `~` is the user's home directory: give file tools the expanded, absolute path.

| In the skill folder | What it is |
| --- | --- |
| `tasks/` | One entry point per kind of request. Start here. |
| `procedures/` | The detailed procedure for each specialist role. The tasks send you to them. |
| `docs/api-reference.md` | Request fields, response shapes and workflows for every endpoint. |
| `scripts/` | The API wrappers. Run `.sh` files with `bash` and `.py` files with `python3`, by full path. |
| `examples/` | Request bodies that are ready to send. |
| `data/` | Cache that the scripts create: `corpus-index.json` and `research-budget/`. Absent until first use. |

**The user's working directory** is where the texts and the results live. Stay in it; do not `cd` into the skill folder. The procedures use these folders there, and you create them when they are needed:

| In the working directory | What it is |
| --- | --- |
| `sources/` | Source texts, one file per language: `<work>.bo.txt`, `<work>.sa.txt`, `<work>.zh.txt`, `<work>.pa.txt`. OCR output goes here too. |
| `references/` | The user's own glossaries, style guides and earlier translations |
| `output/` | What you write: `translations/`, `documents/<work>/`, `critical-editions/`, `intertextuality/` |

A user who only pasted a passage needs none of these in advance. Work from the paste and create `output/` for what you write.

**Requirements:** `bash`, `curl`, `jq`, `python3`. For .docx, .pdf and .epub reference files also `pandoc` and `pdftotext`. If one is missing, give the user the install command (`brew install jq`, `apt install jq`) before going on.

**On Windows** the `.sh` wrappers need a bash shell. Git for Windows provides `bash` and `curl`, and OpenCode runs its commands in Git Bash when the `SHELL` environment variable points at `C:\Program Files\Git\bin\bash.exe`. Python has to run in UTF-8 mode (`PYTHONUTF8=1`, or Python 3.15 and later), otherwise it fails on Tibetan, Chinese and diacritics. If a command fails because `bash`, `jq` or `python3` is not found, or with a `UnicodeEncodeError`, tell the user which of these is missing instead of retrying.

## Pick the task

Read the task file, then the procedure it names, before the first API call. Do not improvise a procedure from this page.

- **`~/.config/opencode/skills/dharmamitra/tasks/translate.md`**: Translate a source passage or file (Sanskrit / Tibetan / Pali / Chinese) using DharmaMitra's cat-translate API, threading in any reference glossaries the user has under references/.
- **`~/.config/opencode/skills/dharmamitra/tasks/research-translate.md`**: Translate a Tibetan, Sanskrit or Chinese passage or file yourself (the session's own model), researching each paragraph with DharmaMitra's parallel-passage search and the MITRA dictionary (3 + 3 calls per paragraph).
- **`~/.config/opencode/skills/dharmamitra/tasks/document-translate.md`**: Scholarly translation of a whole document (Tibetan, Sanskrit or Chinese) by the session's own model, with document context carried between chunks, a growing project glossary, analysis before rendering, 3 + 3 research calls per chunk, completeness checks, independent review and uncertainty markers.
- **`~/.config/opencode/skills/dharmamitra/tasks/ocr.md`**: Turn a scanned PDF or page image into text with DharmaMitra's OCR (Tibetan dbu can and dbu med, Sanskrit and other Indic scripts), ready to translate or search.
- **`~/.config/opencode/skills/dharmamitra/tasks/find-parallels.md`**: Search the canonical Buddhist corpus (Kangyur / Tengyur / Taishō / Pali Nikāyas / Sanskrit critical editions) for parallels to a given passage or phrase via DharmaMitra's /primary/ endpoint.
- **`~/.config/opencode/skills/dharmamitra/tasks/critical-edition.md`**: Run a full philological pass on a passage — retrieve cross-language parallels, compare witnesses, surface variant readings and possible emendations, write a critical apparatus to output/critical-editions/.
- **`~/.config/opencode/skills/dharmamitra/tasks/intertextuality.md`**: Map how a text relates to the rest of the canon — which works quote / share / rework it, where its passages travel across collections and languages. Drives DharmaNexus's matches / table-view layer and writes an intertextuality report to output/intertextuality/.

Two more task files are steps you take inside the work above. Do not offer them to the user as things to ask for; use them when a request needs them (the user cites a segmentnr; a title has to become a corpus filename):

- `~/.config/opencode/skills/dharmamitra/tasks/lookup-segment.md`: Fetch a single canonical passage by its DharmaMitra segmentnr (e.g. BO_K01_D0006:42b-3).
- `~/.config/opencode/skills/dharmamitra/tasks/identify-text.md`: Resolve a human description (title / author / topic) to a DharmaNexus corpus filename, offline, via the local fuzzy matcher. The filename then feeds intertextuality and search queries.

Three of these translate, and they differ in who does the translating:

- **translate**: DharmaMitra's translation API writes the translation. It can weigh several language witnesses of one passage against each other, it takes Pali, and it translates into any target language.
- **research-translate**: you write the translation, paragraph by paragraph, into English, from Tibetan, Sanskrit or Chinese (Pali has search but no dictionary). The APIs are your research tools.
- **document-translate**: you translate a whole document into English as scholarly translation, with a project glossary, analysis before rendering, checks, review and footnotes for a human reviser.

If the request does not show which of the three the user wants, ask once, with these three as the options.

## Reading the task and procedure files

They are generated from the DharmaMitra starter for Claude Code and keep its wording. Read them with these conventions:

- **Delegating.** There are no DharmaMitra subagents here. "Delegate to the **<name>** procedure", or "the <name> subagent", means: read that procedure file and do that step yourself, in this session, then carry on with the task. The one exception is the independent reviewer in the document-translator procedure. It needs a reader with no other context, so give that review to a subagent if this session can start one. If it cannot, do the review as a separate pass and record in the working file that it was not independent.
- **`<request>`** stands for what the user asked for: the text, path, title or segmentnr they gave.
- **`/name`** refers to the task file of that name. A flag such as `--engine gemini` is something the user may say in the request.
- **Paths.** Everything in the skill folder (scripts, `data/`, task, procedure and doc files) is written with its full path. `sources/`, `references/` and `output/` always mean the user's working directory.
- **Corpus index.** The text identifier downloads `data/corpus-index.json` by itself the first time it runs, which takes a few seconds. Nothing refreshes it afterwards, so at the start of an intertextuality task run `python3 ~/.config/opencode/skills/dharmamitra/scripts/build-corpus-index.py --max-age-days 30 --quiet`. It does nothing while the index is fresh.
- **Research budgets** are kept per passage id in `~/.config/opencode/skills/dharmamitra/data/research-budget/`, and every project on this machine shares that folder. The scripts print paths in it relative to the skill folder. Before the first paragraph or chunk of a run, check its budget with `python3 ~/.config/opencode/skills/dharmamitra/scripts/research.py budget --passage <id>`. If calls are already spent on a passage you have not researched in this run, an earlier run used the same work name: choose a different `<work>` for the ids (add the date, for example) so that the run starts with full budgets.

## Defaults you should follow

- Chunk size for translation: **3–5 sentences**, ~80–150 source words.
- `max_depth` on `/primary/`: **30** for agent use. Bump only on explicit request.
- `do_ranking` on `/primary/`: **`false`** for agent use. The ranker is browser-UI-tuned; an LLM consuming the raw hits doesn't need it and skipping it is faster.
- `focus`: **`equal`** unless the user nominates a base text.
- `style_instruction`: derive from the user's brief, or default to `"balanced"`. Write it as prose, not as a tag.
- `target_language`: always a label string (`"english"`, not `"en"`).
- Always pipe `/primary/` responses through `--trim` before reading the JSON — the `vector` field will otherwise wreck your context window.
- Cite using the returned `src_link`. Don't construct DharmaMitra URLs.
- OCR: leave `--model` on `auto`, write the text to `sources/<work>.<lang>.txt`, and run the parts of a split PDF one at a time.
- Intertextuality: resolve a title to a `filename` with `identify-text.py` and **confirm it by `displayName`** before any `nexus.sh` call. Always run `nexus.sh table` with `--agg` first, then drill.

## Anti-patterns

- Don't translate a 5 000-word chapter in one cat-translate call. The synthesis is multi-source per call, not a chunker.
- Don't set `--max-time` below 90 s.
- Don't drop `max_depth` to `200` just because that's the API default — for LLM consumption it's wasteful.
- Don't lose the per-witness segmentnr when citing — that's the philological audit trail.
- Don't strip `summary` from `/primary/` results before triage; it's often the only signal that a hit is a quotation in a commentary vs. the canonical text itself.
- Don't read an empty `nexus.sh table` result as "no intertextual relationship" — not every text's overlaps are precomputed, and a mistyped filter `filename` silently returns 0. Confirm the ID, then fall back to the root text or to `matches` / `/primary/` on its segments.
- Don't draw a count or a yes/no from a non-`--all` `table` — bare results are page 0 only (100 rows) and can undercount by 10×. Census with `--all`, or filter server-side with `--include-files <B> --all`.
- Don't translate from OCR output you have not compared with the page image, and don't start several `ocr.sh` runs at once: the server allows two jobs per network address.
- Don't dump every row of a large `table` result into the report — lead with the `--agg` shape, then quote the parallels that carry the argument.

## Quick checks

To confirm the install, or to show the user what a call returns:

```bash
# Resolve a description to a corpus filename (local after the first run)
python3 ~/.config/opencode/skills/dharmamitra/scripts/identify-text.py "yasomitra abhidharma commentary" --table

# Semantic search, English query against the Tibetan corpus
bash ~/.config/opencode/skills/dharmamitra/scripts/primary-search.sh --file ~/.config/opencode/skills/dharmamitra/examples/primary-search-semantic.json --trim

# Multi-witness translation of a sūtra opening (Sanskrit + Tibetan)
bash ~/.config/opencode/skills/dharmamitra/scripts/cat-translate.sh --file ~/.config/opencode/skills/dharmamitra/examples/cat-translate-sutra-opening.json --pretty

# Which texts share material with the Abhidharmakośabhāṣya (page 0 only)
bash ~/.config/opencode/skills/dharmamitra/scripts/nexus.sh table SA_T07_vakobhau --agg

# OCR of a scanned page or PDF of the user's (uploads the file)
bash ~/.config/opencode/skills/dharmamitra/scripts/ocr.sh <scan.pdf or page.jpg> --out sources/<work>.bo.txt
```

The translation call takes 3 to 8 seconds, search 0.3 to 3 seconds, DharmaNexus calls 1 to 5 seconds, OCR 1 to 3 seconds per page.

## Procedures

The tasks name the procedure to follow. Each procedure file opens with a line saying when it applies. Go to one directly when a request fits it and no task does, for example when the user only wants their reference files read into a translation brief.

- `~/.config/opencode/skills/dharmamitra/procedures/reference-reader.md`
- `~/.config/opencode/skills/dharmamitra/procedures/translator.md`
- `~/.config/opencode/skills/dharmamitra/procedures/research-translator.md`
- `~/.config/opencode/skills/dharmamitra/procedures/document-translator.md`
- `~/.config/opencode/skills/dharmamitra/procedures/corpus-searcher.md`
- `~/.config/opencode/skills/dharmamitra/procedures/philologist.md`
- `~/.config/opencode/skills/dharmamitra/procedures/intertextual-researcher.md`

## Resources

- `~/.config/opencode/skills/dharmamitra/docs/api-reference.md`: every endpoint's fields and response shape, and the workflows in short form.
- `~/.config/opencode/skills/dharmamitra/examples/`: request bodies for `cat-translate`, `/primary/` (semantic, exact phrase, by segmentnr) and DharmaNexus (`matches`, `table`).
- Each script prints its usage with `--help`.
- Source of this skill: https://github.com/dharmamitra/dharmamitra-claude-code-agent
