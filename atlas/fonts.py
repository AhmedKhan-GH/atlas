"""Fetch and verify Sternbild display fonts required for LuaLaTeX tome builds."""

from __future__ import annotations

import hashlib
import os
import shutil
import urllib.request
from pathlib import Path

FONTS_BASE_URL = "https://ahmedkhan-gh.github.io/organization/assets/fonts"

LATEX_FONTS: dict[str, str] = {
    "SternbildDisplay-Regular.otf": "fd9faa5b329c7dae96149bdb959b752e81041279d3010fd87072138b61d47b7a",
    "AtlasDisplay-Regular.otf": "94d01d8af997d00eeb93a670327c1ed69c996a12504eeffa2175471248434f54",
    "COPYRIGHT-atlasdisplay.txt": "e4da9f0804cbc910a5f35e64daae97bb53fffea5102dd80f4500878abc114bc1",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _read_font_bytes(name: str, source_dir: Path | None, base_url: str) -> bytes:
    if source_dir is not None:
        source = source_dir / name
        if not source.is_file():
            raise FileNotFoundError(f"Missing font asset in STERNBILD_FONTS_DIR: {source}")
        return source.read_bytes()
    url = f"{base_url.rstrip('/')}/{name}"
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read()


def ensure_latex_fonts(
    root: Path,
    dest: Path,
    *,
    fonts: dict[str, str] | None = None,
    base_url: str = FONTS_BASE_URL,
) -> Path:
    """Cache verified LaTeX font files in root/_build/fonts and copy them into dest/latex/fonts."""
    pinned = LATEX_FONTS if fonts is None else fonts
    env_dir = os.environ.get("STERNBILD_FONTS_DIR", "").strip()
    source_dir = Path(env_dir) if env_dir else None
    cache_dir = root / "_build" / "fonts"
    target_dir = dest / "latex" / "fonts"
    cache_dir.mkdir(parents=True, exist_ok=True)
    target_dir.mkdir(parents=True, exist_ok=True)

    for name, expected in pinned.items():
        cached = cache_dir / name
        if not (cached.is_file() and sha256_bytes(cached.read_bytes()) == expected):
            data = _read_font_bytes(name, source_dir, base_url)
            actual = sha256_bytes(data)
            if actual != expected:
                raise ValueError(f"{name}: SHA256 mismatch (expected {expected}, got {actual})")
            staging = cache_dir / f".{name}.{os.getpid()}.tmp"
            staging.write_bytes(data)
            staging.replace(cached)
        shutil.copyfile(cached, target_dir / name)

    return target_dir
