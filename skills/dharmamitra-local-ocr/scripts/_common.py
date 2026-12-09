"""Shared by the two runners: read the inputs into pages, keep finished pages, join the text.

Standard library only at import time. Pillow and pypdfium2 are imported where they are used, so that
doctor.py can import this file without them.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
import time
from html.parser import HTMLParser
from pathlib import Path

IMAGE_SUFFIXES = {".jpg", ".jpeg", ".png", ".webp", ".tif", ".tiff", ".bmp"}
BLOCK_TAGS = {"p", "div", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "table", "blockquote", "section"}


def runner_args(doc: str, default_dpi: int) -> argparse.Namespace:
    ap = argparse.ArgumentParser(description=doc, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("inputs", nargs="*", help="PDFs, page images, or folders of page images")
    ap.add_argument("--out", help="the text file to write, for example sources/mytext.sa.txt")
    ap.add_argument("--pages", help="only these pages, counted over all inputs: 1-20,35")
    ap.add_argument("--limit", type=int, help="read at most this many unread pages, then stop (smoke test)")
    ap.add_argument("--redo", action="store_true", help="read pages again that were already read")
    ap.add_argument("--dpi", type=int, default=default_dpi, help=f"resolution for PDF pages (default {default_dpi})")
    ap.add_argument("--no-page-marks", action="store_true", help="leave the [[page N]] lines out of the text")
    ap.add_argument("--setup", action="store_true", help="install, download and load the model, then stop")
    a = ap.parse_args()
    if not a.setup and (not a.inputs or not a.out):
        ap.error("give at least one input and --out FILE (or --setup to only prepare the model)")
    for raw in a.inputs:  # before the model loads, which takes a while
        path = Path(raw).expanduser()
        if not path.exists():
            raise SystemExit(f"{path}: no such file or folder")
        if path.is_file() and path.suffix.lower() != ".pdf" and path.suffix.lower() not in IMAGE_SUFFIXES:
            raise SystemExit(f"{path}: not a PDF or an image ({', '.join(sorted(IMAGE_SUFFIXES))})")
    return a


def parse_pages(spec: str | None, total: int) -> list[int]:
    """'1-3,7' -> [1, 2, 3, 7]; None -> every page. Pages are counted from 1."""
    if not spec:
        return list(range(1, total + 1))
    wanted: set[int] = set()
    for part in spec.split(","):
        part = part.strip()
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", part)
        if not m:
            raise SystemExit(f"--pages: cannot read '{part}'. Write it like 1-20,35")
        lo, hi = int(m.group(1)), int(m.group(2) or m.group(1))
        if lo < 1 or hi < lo:
            raise SystemExit(f"--pages: '{part}' is not a valid range")
        wanted.update(range(lo, hi + 1))
    beyond = sorted(n for n in wanted if n > total)
    if beyond:
        raise SystemExit(f"--pages: page {beyond[0]} asked for, but the inputs have {total} pages")
    return sorted(wanted)


def collect(inputs: list[str]) -> list[tuple[Path, int | None]]:
    """Every page of every input, in order: (file, page index inside a PDF or None for an image)."""
    import pypdfium2

    pages: list[tuple[Path, int | None]] = []
    for raw in inputs:
        path = Path(raw).expanduser()
        if path.is_dir():
            images = sorted(p for p in path.iterdir() if p.suffix.lower() in IMAGE_SUFFIXES)
            if not images:
                raise SystemExit(f"{path}: no page images in this folder")
            pages += [(p, None) for p in images]
        elif not path.is_file():
            raise SystemExit(f"{path}: no such file or folder")
        elif path.suffix.lower() == ".pdf":
            pdf = pypdfium2.PdfDocument(str(path))
            pages += [(path, i) for i in range(len(pdf))]
            pdf.close()
        elif path.suffix.lower() in IMAGE_SUFFIXES:
            pages.append((path, None))
        else:
            raise SystemExit(f"{path}: not a PDF or an image ({', '.join(sorted(IMAGE_SUFFIXES))})")
    return pages


def load(page: tuple[Path, int | None], dpi: int):
    """The page as an RGB image."""
    from PIL import Image, ImageOps

    path, index = page
    if index is None:
        with Image.open(path) as im:
            return ImageOps.exif_transpose(im).convert("RGB")
    import pypdfium2

    pdf = pypdfium2.PdfDocument(str(path))
    try:
        return pdf[index].render(scale=dpi / 72).to_pil().convert("RGB")
    finally:
        pdf.close()


class _Text(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.parts: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "br" or tag in BLOCK_TAGS:
            self.parts.append("\n")
        elif tag in ("td", "th"):
            self.parts.append("\t")

    def handle_endtag(self, tag):
        if tag in BLOCK_TAGS:
            self.parts.append("\n")

    def handle_data(self, data):
        self.parts.append(data)


def html_to_text(markup: str) -> str:
    parser = _Text()
    parser.feed(markup or "")
    text = html.unescape("".join(parser.parts))
    lines = [re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines()]
    return "\n".join(line for line in lines if line)


def run(a: argparse.Namespace, model: str, read) -> None:
    """Read the pages that are still missing with read(image) -> text, then join everything into --out.

    Each finished page is kept as OUT.pages/0001.txt, so a run that stops goes on where it was.
    """
    out = Path(a.out).expanduser()
    store = out.parent / (out.name + ".pages")
    pages = collect(a.inputs)
    wanted = parse_pages(a.pages, len(pages))
    unread = [n for n in wanted if a.redo or not (store / f"{n:04d}.txt").is_file()]
    todo = unread if a.limit is None else unread[: a.limit]
    store.mkdir(parents=True, exist_ok=True)
    print(f"{len(pages)} pages in the inputs, {len(wanted)} wanted, {len(wanted) - len(unread)} already read; "
          f"reading {len(todo)} now with {model}.", flush=True)

    started, empty = time.time(), []
    for count, n in enumerate(todo, 1):
        t = time.time()
        try:
            text = read(load(pages[n - 1], a.dpi)).strip()
        except KeyboardInterrupt:
            print("\nStopped. Run the same command again to go on from this page.", file=sys.stderr)
            raise SystemExit(130)
        (store / f"{n:04d}.txt").write_text(text + "\n", encoding="utf-8")
        if not text:
            empty.append(n)
        print(f"  page {n} ({count}/{len(todo)}): {len(text)} characters, {time.time() - t:.1f} s", flush=True)

    done = [n for n in wanted if (store / f"{n:04d}.txt").is_file()]
    parts = []
    for n in done:
        text = (store / f"{n:04d}.txt").read_text(encoding="utf-8").strip()
        parts.append(text if a.no_page_marks else f"[[page {n}]]\n{text}")
    out.write_text("\n\n".join(parts) + "\n", encoding="utf-8")
    left = len(wanted) - len(done)
    took = time.time() - started
    print(f"Wrote {out} ({len(done)} of {len(wanted)} pages"
          + (f", {took / len(todo):.1f} s per page" if todo else "")
          + (f"; {left} still to read: run the same command again" if left else "") + ").")
    if empty:
        print(f"No text came back for page(s) {', '.join(map(str, empty))}: blank, or the model failed. Look at them.")
    print("This is machine transcription. It has not been proofread.")
