"""Check this computer for local OCR: what it has, which of the two models it can run, what is downloaded.

    uv run doctor.py        (or: python3 doctor.py)

Standard library only. It changes nothing and downloads nothing.
"""
from __future__ import annotations

import os
import platform
import shutil
import subprocess
from pathlib import Path

MODELS = {
    "MITRA Sanskrit OCR": ("buddhist-nlp/mitra-sanskrit-ocr-gguf", 1.5),
    "Yigdzin 1 (Tibetan)": ("BDRC/tibetan-ocr", 1.6),
}


def out(*cmd: str) -> str:
    try:
        return subprocess.run(cmd, capture_output=True, text=True, timeout=15).stdout.strip()
    except (OSError, subprocess.SubprocessError):
        return ""


def memory_gb() -> float:
    if platform.system() == "Darwin":
        return int(out("sysctl", "-n", "hw.memsize") or 0) / 2**30
    if platform.system() == "Windows":
        text = out("powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory")
        return int(text or 0) / 2**30
    try:
        return os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30
    except (ValueError, OSError):
        return 0.0


def hf_cache() -> Path:
    if os.environ.get("HF_HUB_CACHE"):
        return Path(os.environ["HF_HUB_CACHE"])
    return Path(os.environ.get("HF_HOME", Path.home() / ".cache" / "huggingface")) / "hub"


def downloaded(repo: str) -> bool:
    folder = hf_cache() / ("models--" + repo.replace("/", "--")) / "snapshots"
    return folder.is_dir() and any(p.suffix in (".gguf", ".safetensors") for p in folder.rglob("*"))


def main() -> None:
    system, machine = platform.system(), platform.machine()
    apple = system == "Darwin" and machine == "arm64"
    chip = out("sysctl", "-n", "machdep.cpu.brand_string") if system == "Darwin" else platform.processor() or machine
    mem = memory_gb()
    free = shutil.disk_usage(Path.home()).free / 2**30
    nvidia = out("nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader") if shutil.which("nvidia-smi") else ""
    llama = shutil.which("llama-server")
    uv = shutil.which("uv")

    print(f"Computer: {system} {machine}, {chip}")
    print(f"Memory:   {mem:.0f} GB" if mem else "Memory:   unknown")
    print(f"Free disk in the home folder: {free:.0f} GB")
    print(f"NVIDIA GPU:   {nvidia or 'none found'}")
    print(f"uv:           {uv or 'MISSING: install it from https://docs.astral.sh/uv/ (the scripts run with it)'}")
    print(f"llama-server: {llama or 'missing (needed for Sanskrit only): macOS `brew install llama.cpp`, else https://github.com/ggml-org/llama.cpp/releases'}")
    print()

    # Sanskrit runs through llama.cpp everywhere; Tibetan through PyTorch.
    if not llama:
        sanskrit = "NO until llama-server is installed"
    elif apple or nvidia:
        sanskrit = "GOOD" + (" (about 15 to 25 s a page on Apple Silicon)" if apple else " (needs a llama.cpp build with CUDA to use the GPU)")
    else:
        sanskrit = "SLOW (CPU only: a minute or more a page)"
    if nvidia or apple:
        tibetan = "GOOD" + (" (about 5 to 10 s a page on Apple Silicon)" if apple else "")
    else:
        tibetan = "SLOW (CPU only: a minute or more a page)"
    if mem and mem < 8:
        sanskrit = tibetan = "NO (under 8 GB of memory)"
    verdicts = {"MITRA Sanskrit OCR": sanskrit, "Yigdzin 1 (Tibetan)": tibetan}

    need = 0.0
    for name, (repo, size) in MODELS.items():
        have = downloaded(repo)
        need += 0 if have else size
        print(f"{name}: {verdicts[name]}")
        print(f"    {repo}: " + ("already downloaded" if have else f"not downloaded yet, about {size} GB"))
    need += 3  # Python packages (PyTorch among them) on the first run
    print()
    if free < need + 2:
        print(f"WARNING: about {need:.0f} GB are needed for the models and their software, and only {free:.0f} GB are free.")
    else:
        print(f"Disk: fine (up to about {need:.0f} GB are needed, {free:.0f} GB are free).")
    if not (apple or nvidia):
        print("This computer has no GPU the models can use. For more than a few pages, DharmaMitra's online OCR "
              "(the `dharmamitra` skill, task `ocr`) is the faster way.")


if __name__ == "__main__":
    main()
