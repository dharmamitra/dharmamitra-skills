# /// script
# requires-python = ">=3.11,<3.14"
# dependencies = [
#   "transformers>=5.15",
#   "torch>=2.6",
#   "torchvision",
#   "accelerate",
#   "huggingface_hub",
#   "pypdfium2>=4.30",
#   "pillow>=10",
# ]
# ///
"""OCR Tibetan on this computer with BDRC's Yigdzin 1 (BDRC/tibetan-ocr).

    uv run ocr_tibetan.py --setup                                download and load the model, then stop
    uv run ocr_tibetan.py pecha.pdf --out sources/mytext.bo.txt --limit 3          smoke test
    uv run ocr_tibetan.py pecha.pdf --out sources/mytext.bo.txt                    the rest (resumable)

Yigdzin 1 reads Tibetan pecha, modern print and manuscripts, dbu can and dbu med. It is the model behind
"MITRA BDRC" on dharmamitra.org. It runs here with PyTorch: on an NVIDIA GPU, on Apple Silicon (Metal), or
on the CPU (slow). The first run installs PyTorch and downloads the model, about 1.6 GB, into the Hugging
Face cache. Nothing is uploaded.

Give it whole page images as they are; do not cut pages into lines. Inputs are PDFs, page images or folders
of page images. Finished pages are kept in OUT.pages/, so a run that stops goes on from the next unread
page when the same command is run again.

    --device cuda|mps|cpu    where to run (default: the best one found)
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from _common import run, runner_args  # noqa: E402

REPO = "BDRC/tibetan-ocr"
# The model and the helper file that is run from its repository are fixed to this revision.
REVISION = "50506eb6d8ed8738df86b448f6f6cdc688de29ea"
PROMPT = "Extract all Tibetan text. Preserve line breaks."
MAX_NEW_TOKENS = 4096


def main() -> None:
    device = None
    if "--device" in sys.argv:  # one option more than the shared ones
        i = sys.argv.index("--device")
        if i + 1 >= len(sys.argv) or sys.argv[i + 1] not in ("cuda", "mps", "cpu"):
            raise SystemExit("--device must be cuda, mps or cpu")
        device = sys.argv[i + 1]
        del sys.argv[i:i + 2]
    a = runner_args(__doc__, default_dpi=200)

    import torch
    from huggingface_hub import hf_hub_download
    from transformers import AutoModelForImageTextToText, AutoProcessor, LogitsProcessorList
    from transformers.utils import logging as hf_logging

    hf_logging.set_verbosity_error()  # the load prints warnings that do not matter here
    hf_logging.disable_progress_bar()

    if device is None:
        device = "cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu"
    dtype = {"cuda": torch.bfloat16, "mps": torch.float16}.get(device, torch.float32)
    print(f"Loading Yigdzin 1 on {device} (downloads {REPO}, about 1.6 GB, if it is not here yet) …", flush=True)
    processor = AutoProcessor.from_pretrained(REPO, revision=REVISION)
    model = AutoModelForImageTextToText.from_pretrained(REPO, revision=REVISION, dtype=dtype).to(device).eval()

    # BDRC's guard against the model repeating itself; it leaves real repetition (mantras) alone.
    spec = importlib.util.spec_from_file_location(
        "dry_logits_processor", hf_hub_download(REPO, "dry_logits_processor.py", revision=REVISION))
    dry = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(dry)

    messages = [{"role": "user", "content": [{"type": "image"}, {"type": "text", "text": PROMPT}]}]
    prompt = processor.apply_chat_template(messages, add_generation_prompt=True, tokenize=False)

    def read(image) -> str:
        inputs = processor(text=[prompt], images=[image], return_tensors="pt").to(device)
        # The model was trained with image tokens in sequential positions. Without this line whole pages
        # lose and merge lines.
        inputs["mm_token_type_ids"] = torch.zeros_like(inputs["input_ids"])
        start = inputs["input_ids"].shape[1]
        guard = LogitsProcessorList([dry.make_hf_dry_processor(
            prompt_len=start, multiplier=0.8, base=1.75, allowed_length=12)])
        with torch.inference_mode():
            # use_cache: the model's own settings leave it off, which makes a page take minutes.
            out = model.generate(**inputs, do_sample=False, max_new_tokens=MAX_NEW_TOKENS, use_cache=True,
                                 logits_processor=guard)
        return processor.batch_decode(out[:, start:], skip_special_tokens=True)[0]

    if a.setup:
        from PIL import Image
        with Image.new("RGB", (800, 200), "white") as blank:
            read(blank)
        print(f"Yigdzin 1 is ready (running on {device}).")
        return
    run(a, f"Yigdzin 1 on {device}", read)


if __name__ == "__main__":
    main()
