---
name: dharmamitra-local-ocr
description: OCR scans of Tibetan and Sanskrit texts on the user's own computer, with nothing uploaded. Two open models - BDRC's Yigdzin 1 for Tibetan (pecha, modern print, manuscripts, dbu can and dbu med) and MITRA Sanskrit OCR for printed Sanskrit in Devanagari or IAST. Checks the machine, downloads the model once (about 1.5 GB each), runs a smoke test, then reads PDFs, page images or folders of images into a text file, resumably. Use when the user wants to OCR, transcribe or make searchable a Tibetan or Sanskrit scan locally or offline, when the material is confidential or must not be uploaded, when there are too many pages for an online service, or when they mention Yigdzin, BDRC OCR, MITRA OCR or mitra-sanskrit-ocr. For OCR through DharmaMitra's server, with no setup, use the ocr task of the dharmamitra skill instead.
version: 1.0.0
author: DharmaMitra
---

# DharmaMitra local OCR (Tibetan and Sanskrit)

This skill runs OCR on the user's own computer. The scans are not uploaded; the only network use is the one-time download of each model and its software.

| Model | Reads | Download | Runs with | Speed on an Apple M5 Max |
| --- | --- | --- | --- | --- |
| **Yigdzin 1** (`BDRC/tibetan-ocr`, by BDRC) | Tibetan: pecha, modern print, manuscripts; dbu can and dbu med | 1.6 GB | PyTorch: NVIDIA GPU, Apple Silicon, or CPU (slow) | about 2 to 8 s a page |
| **MITRA Sanskrit OCR** (`buddhist-nlp/mitra-sanskrit-ocr`) | printed Sanskrit in Devanagari or IAST; English and Japanese in the same edition | 1.5 GB | llama.cpp (`llama-server`): Apple Silicon, NVIDIA, or CPU (slow) | about 15 to 25 s a page |

These are the models behind "MITRA BDRC" and "MITRA Surya" on dharmamitra.org. Each reads its own script only: Yigdzin does not read Sanskrit, and MITRA Sanskrit OCR reads Tibetan pecha and dbu med poorly.

**Local or online?** DharmaMitra's online OCR (the `ocr` task of the `dharmamitra` skill) needs no setup and is faster. Use this skill when the scans must stay on the computer, when the user wants to work offline after the download, or for a large job that would run into the online limits. If the user has not said which they want and the material is not confidential, say that both exist and ask once.

## Paths and running the scripts

The scripts are in this skill's `scripts/` folder and run with `uv run`. In the commands below `SCRIPTS` stands for the full path of that folder, for example `~/.config/opencode/skills/dharmamitra-local-ocr/scripts`. If your tool named a different base directory when it loaded this skill, use that. **Write the real path out in every command; do not put it in a shell variable.** Stay in the user's working directory and do not `cd` into the skill folder.

The runners carry their own dependencies, so `uv` installs them on the first run (a minute or two; PyTorch is among them). If `uv` is missing, give the user the install command from https://docs.astral.sh/uv/ and wait.

## Workflow

Follow the steps in order. Use plain words with the user.

### 1. Check the machine

```bash
uv run SCRIPTS/doctor.py
```

It prints the chip, memory, free disk, whether `uv`, `llama-server` and an NVIDIA GPU are there, a verdict for each model (GOOD, SLOW or NO) and whether the model is already downloaded. It changes nothing.

- **NO for Sanskrit because `llama-server` is missing**: give the user the command (`brew install llama.cpp` on macOS; on Windows and Linux a release from https://github.com/ggml-org/llama.cpp/releases with `llama-server` on the PATH). Ask before installing it yourself.
- **SLOW** (no usable GPU): a page takes a minute or more. Say so, and offer the online OCR for anything over a few pages.
- A disk warning: tell the user how much space is needed before going on.

### 2. Ask what is needed

Skip what the request already answers. Ask the rest in one go:

1. **The scans.** Path to the PDF, the images or the folder, and roughly how many pages.
2. **The script.** Tibetan or Sanskrit? If one volume has both (a Sanskrit edition with a Tibetan text facing it), each model is run over its own pages with `--pages`.
3. **Where the text should go.** Default: `sources/<work>.bo.txt` for Tibetan, `sources/<work>.sa.txt` for Sanskrit, in the working directory. That is where the `dharmamitra` skill looks for source texts.
4. **May you look at the pages and the text yourself?** Ask this when the material may be unpublished, restricted or private. See "Confidential material" below.

If the PDF already has a text layer in the right script (`pdftotext file.pdf - | head`), say so and ask whether OCR is still wanted.

### 3. Download the model

Tell the user the plan in two sentences: which model, the download size, and the time (pages times the speed in the table, or the doctor's verdict). Wait for their OK before a download they have not asked for. Then:

```bash
uv run SCRIPTS/ocr_tibetan.py --setup       # Yigdzin 1: installs PyTorch, downloads 1.6 GB, loads the model
uv run SCRIPTS/ocr_sanskrit.py --setup      # MITRA Sanskrit OCR: downloads 1.5 GB, starts llama-server once
```

`--setup` is safe to run again; when the model is there it only loads it. Models are kept in the Hugging Face cache (`~/.cache/huggingface/hub`) and reused.

### 4. Smoke test

```bash
uv run SCRIPTS/ocr_tibetan.py scans/pecha.pdf --out sources/mytext.bo.txt --limit 3
```

`--limit N` reads the next N unread pages and stops. To test pages from different parts of the scan, use `--pages 3,150,290`. Then open one page image and its text (`sources/mytext.bo.txt.pages/0001.txt`) side by side and count clear errors: missing lines, merged lines, a repeated phrase, the wrong script. Show the user one page of output and the real speed. If the result is poor, stop here and say so: the usual causes are the wrong model for the script, a very low resolution (try `--dpi 300`), or pages that need rotating.

### 5. The full run

Run the same command without `--limit`. For more than about 50 pages run it in the background and look at its output from time to time.

```bash
uv run SCRIPTS/ocr_tibetan.py scans/pecha.pdf --out sources/mytext.bo.txt
uv run SCRIPTS/ocr_sanskrit.py scans/edition.pdf --out sources/edition.sa.txt --pages 12-340
```

- **Inputs**: any number of PDFs, page images (JPEG, PNG, WebP, TIFF, BMP) and folders of page images. Pages are counted through all of them in the order given; a folder's images are taken in name order.
- **Resumable**: every finished page is kept in `OUT.pages/` next to the output file. Stopping is safe. The same command goes on from the next unread page, and `--redo` reads pages again.
- **Output**: one text file, pages in order, each under a `[[page N]]` line (`--no-page-marks` leaves these out). Tibetan keeps the line breaks of the page. Sanskrit keeps the page's blocks as paragraphs, running heads and page numbers included.
- **Options**: `--pages 1-20,35`, `--dpi 300` for small print in a PDF (default 200), and for Tibetan `--device cuda|mps|cpu`.
- One run at a time: each model uses a good part of the machine's memory.

### 6. Report

Tell the user: the output file, how many pages were read and at what speed, any pages the run listed as empty, and that this is **machine transcription that has not been proofread**. Then offer the next step: translating or searching the text with the `dharmamitra` skill.

## Confidential material

The OCR runs on this computer and uploads nothing. But **anything you open or print in the chat goes to the model you run on**: a page image you read, a page of output you show, a line you quote. If the user says the material must not leave the machine:

- Do not read the page images, the output file or anything in `OUT.pages/`, and do not print page text.
- Let the user do the checks that need eyes: give them the path of a page image and of its text file and ask what they see.
- Work from the runner's log lines only (page number, characters, seconds).

## What to expect from the models

- **Yigdzin 1** takes whole page images; do not cut pages into lines. On BDRC's 1,070-page benchmark the median page has about 1.4% character errors. It can join lines on dense six-line woodblock pecha, and it struggles with illustrations, non-Tibetan text and damaged pages. The runner uses BDRC's guard against repeated text, which leaves real repetition (mantras, litanies) alone.
- **MITRA Sanskrit OCR** transcribes the print as it stands, misprints included. On three held-out editions it makes 1.7% character errors (base Surya OCR 2: 2.6%). On heavily damaged scans it can drop a line it cannot read, or repeat text; compare a few pages line by line with the image, not only character by character.
- A page for which no text comes back is listed at the end of the run. Look at it: it is blank, or the model failed on it.

## Where this has been tested

On Apple Silicon (M5 Max, 36 GB, macOS): both models, PDFs, images and folders. The NVIDIA and CPU paths follow the models' own instructions but have not been run by us. On Windows the Sanskrit runner needs `llama-server` on the PATH, and PyTorch from PyPI is the CPU build, so Yigdzin runs on the CPU there unless a CUDA build of PyTorch is installed. If a run fails on such a machine, show the user the error and offer the online OCR instead of retrying.

## Licences and credit

- **Yigdzin 1**: Apache-2.0. By the Buddhist Digital Resource Center (Elie Roux, Eric Werner), funded by the Khyentse Foundation. https://huggingface.co/BDRC/tibetan-ocr
- **MITRA Sanskrit OCR**: a fine-tune of Datalab's Surya OCR 2, under the same modified AI Pubs OpenRAIL-M licence: free for research and personal use, restricted for commercial use. Read the licence before publishing a large corpus made with it. https://huggingface.co/buddhist-nlp/mitra-sanskrit-ocr
- Name the model in anything published from its output.
- The way this skill works (check the machine, download once, smoke test, resumable run) follows Kwok-leong Tang's `local-ocr` skill (https://github.com/kltng/humanities-skills), which covers Chandra, Surya, NDLOCR-Lite and Indra for other scripts.

## Resources

- Each script prints its options with `--help`: `uv run SCRIPTS/ocr_tibetan.py --help`.
- Source of this skill: https://github.com/dharmamitra/dharmamitra-skills
