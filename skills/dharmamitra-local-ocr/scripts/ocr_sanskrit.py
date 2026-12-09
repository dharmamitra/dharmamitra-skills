# /// script
# requires-python = ">=3.11,<3.13"
# dependencies = [
#   "surya-ocr==0.22.1",
#   "pypdfium2>=4.30",
#   "pillow>=10",
# ]
# ///
"""OCR printed Sanskrit on this computer with MITRA Sanskrit OCR (buddhist-nlp/mitra-sanskrit-ocr).

    uv run ocr_sanskrit.py --setup                               download and load the model, then stop
    uv run ocr_sanskrit.py edition.pdf --out sources/edition.sa.txt --limit 3      smoke test
    uv run ocr_sanskrit.py edition.pdf --out sources/edition.sa.txt                the rest (resumable)

The model is a fine-tune of Surya OCR 2 for Devanagari and romanized (IAST) Sanskrit print. It runs through
llama.cpp: the `llama-server` program must be installed (macOS: brew install llama.cpp). The first run
downloads about 1.5 GB into the Hugging Face cache. Nothing is uploaded.

Inputs are PDFs, page images or folders of page images. Finished pages are kept in OUT.pages/, so a run that
stops goes on from the next unread page when the same command is run again.
"""
from __future__ import annotations

import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import html_to_text, run, runner_args  # noqa: E402

REPO = "buddhist-nlp/mitra-sanskrit-ocr-gguf"
SKIP = {"Picture", "Figure"}  # running heads and page numbers are kept: editions are cited by them


def main() -> None:
    a = runner_args(__doc__, default_dpi=200)
    if not shutil.which(os.environ.get("LLAMA_CPP_BINARY", "llama-server")):
        raise SystemExit("llama-server is not installed. On macOS: brew install llama.cpp. On Windows and Linux: "
                         "https://github.com/ggml-org/llama.cpp/releases (put llama-server on the PATH). Then run again.")

    # The client reads its settings from the environment when it is imported.
    os.environ.setdefault("SURYA_INFERENCE_BACKEND", "llamacpp")
    os.environ.setdefault("SURYA_GGUF_REPO", REPO)
    os.environ.setdefault("SURYA_GGUF_MODEL_FILE", "mitra-sanskrit-ocr.gguf")
    os.environ.setdefault("SURYA_GGUF_MMPROJ_FILE", "mitra-sanskrit-ocr-mmproj.gguf")
    # Full page resolution. Without it llama.cpp reads the page at about half the resolution the model was
    # trained at, and errors on small type rise.
    os.environ.setdefault("LLAMA_CPP_EXTRA_ARGS", "--image-max-tokens 6144")

    from PIL import Image
    from surya.inference import SuryaInferenceManager
    from surya.recognition import RecognitionPredictor

    print(f"Starting MITRA Sanskrit OCR with llama.cpp (downloads {REPO}, about 1.5 GB, if it is not here yet) …",
          flush=True)
    rec = RecognitionPredictor(SuryaInferenceManager())
    if a.setup:
        with Image.new("RGB", (800, 200), "white") as blank:  # one tiny page makes it download and start
            rec([blank])
        print("MITRA Sanskrit OCR is ready.")
        return

    def read(image) -> str:
        page = rec([image])[0]
        blocks = sorted(page.blocks, key=lambda b: b.reading_order)
        return "\n\n".join(t for t in (html_to_text(b.html) for b in blocks if b.label not in SKIP) if t)

    run(a, "MITRA Sanskrit OCR", read)


if __name__ == "__main__":
    main()
