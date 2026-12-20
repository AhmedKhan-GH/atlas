"""Fetch, verify, and convert central Sternbild brand assets and cover metrics."""

from __future__ import annotations

import hashlib
import os
import re
import shutil
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ASSETS_BASE_URL = "https://sternbild-org.github.io/organization/assets"

BRAND_SVGS: dict[str, str] = {
    "sternbild-logo.svg": "dccea146746ea5a196092ee0b918c4720369b179be3a84889962960db50637ca",
    "sternbild-wordmark.svg": "28fbf5fe2d0d92b6b7b09fb22ebbd28e002ab63b7e2e9508662c3bb5560078da",
    "atlas-icon-minerals.svg": "08de66d4d228adb1a8d1272bbb9036dda22194373050ea75c540eefd9c0cb5dc",
    "atlas-wordmark.svg": "1db44862e73397683efc2185279a51f973b7d274f4678c9dc0ddb76d5eab2052",
}

LATEX_FONTS: dict[str, str] = {
    "fonts/IBMPlexSansCondensed-Regular.ttf": "e7437c072eef2ef592ae6f2beb0000446287385907abb57ac1cf07bcbaa2aa33",
}

COVER_TITLE_OVERSHOOT: dict[str, float] = {
    "algebra": 1.0,
}

# Left side-bearings (xMin / 1000 UPM) of IBM Plex Sans Condensed Regular,
# so ink aligns optically to the x = 54 pt grid line as in cover.py.
PLEX_LSB_EM: dict[str, float] = {
    "!": 0.07, '"': 0.076, "#": 0.051, "$": 0.048, "%": 0.058, "&": 0.064,
    "'": 0.076, "(": 0.072, ")": -0.005, "*": 0.026, "+": 0.06, ",": 0.035,
    "-": 0.06, ".": 0.065, "/": 0.008, "0": 0.052, "1": 0.054, "2": 0.063,
    "3": 0.037, "4": 0.034, "5": 0.067, "6": 0.057, "7": 0.061, "8": 0.051,
    "9": 0.057, ":": 0.07, ";": 0.04, "<": 0.082, "=": 0.06, ">": 0.082,
    "?": 0.02, "@": 0.055, "A": 0.021, "B": 0.083, "C": 0.052, "D": 0.083,
    "E": 0.083, "F": 0.083, "G": 0.052, "H": 0.083, "I": 0.053, "J": 0.023,
    "K": 0.083, "L": 0.083, "M": 0.082, "N": 0.083, "O": 0.052, "P": 0.083,
    "Q": 0.052, "R": 0.083, "S": 0.037, "T": 0.021, "U": 0.078, "V": 0.019,
    "W": 0.019, "X": 0.021, "Y": 0.011, "Z": 0.033, "[": 0.083, "\\": 0.037,
    "]": 0.053, "^": 0.043, "_": 0.027, "`": 0.166, "a": 0.039, "b": 0.076,
    "c": 0.041, "d": 0.044, "e": 0.041, "f": 0.026, "g": 0.037, "h": 0.076,
    "i": 0.067, "j": 0.0, "k": 0.076, "l": 0.076, "m": 0.076, "n": 0.076,
    "o": 0.041, "p": 0.076, "q": 0.044, "r": 0.076, "s": 0.032, "t": 0.026,
    "u": 0.071, "v": 0.016, "w": 0.027, "x": 0.019, "y": 0.016, "z": 0.03,
    "{": 0.02, "|": 0.112, "}": 0.053, "~": 0.051,
}

_SVG_TOKEN = re.compile(r"[MmLlHhVvCcQqZz]|[-+]?(?:\d+\.?\d*|\.\d+)(?:[eE][-+]?\d+)?")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def plex_lsb_em(text: str) -> float:
    return PLEX_LSB_EM.get(text[0], 0.0) if text else 0.0


def cover_text_x(short_title: str, subtitle: str, cover_key: str, overshoot: float | None = None) -> tuple[float, float]:
    """Return (title_x, subtitle_x) in 504x720 pt cover coordinates."""
    ov = COVER_TITLE_OVERSHOOT.get(cover_key, 0.0) if overshoot is None else overshoot
    title_x = round(54.0 - ov - plex_lsb_em(short_title) * 54.0, 4)
    sub_x = round(54.0 - plex_lsb_em(subtitle) * 13.0, 4)
    return title_x, sub_x


def _read_asset_bytes(rel_path: str, source_dir: Path | None, base_url: str) -> bytes:
    if source_dir is not None:
        candidate = source_dir / rel_path
        if not candidate.is_file():
            candidate = source_dir / Path(rel_path).name
        if not candidate.is_file():
            raise FileNotFoundError(f"Missing brand asset in STERNBILD_ASSETS_DIR: {rel_path}")
        return candidate.read_bytes()
    url = f"{base_url.rstrip('/')}/{rel_path.lstrip('/')}"
    with urllib.request.urlopen(url, timeout=30) as response:
        return response.read()


def ensure_cached_assets(
    root: Path,
    pinned: dict[str, str],
    *,
    base_url: str = ASSETS_BASE_URL,
) -> dict[str, Path]:
    """Fetch and SHA256-verify central assets into root/_build/brand/."""
    env_dir = os.environ.get("STERNBILD_ASSETS_DIR", "").strip()
    source_dir = Path(env_dir) if env_dir else None
    cache_root = root / "_build" / "brand"
    resolved: dict[str, Path] = {}

    for rel_path, expected in pinned.items():
        cached = cache_root / rel_path
        cached.parent.mkdir(parents=True, exist_ok=True)
        if not (cached.is_file() and sha256_bytes(cached.read_bytes()) == expected):
            data = _read_asset_bytes(rel_path, source_dir, base_url)
            actual = sha256_bytes(data)
            if actual != expected:
                raise ValueError(f"{rel_path}: SHA256 mismatch (expected {expected}, got {actual})")
            staging = cached.parent / f".{cached.name}.{os.getpid()}.tmp"
            staging.write_bytes(data)
            staging.replace(cached)
        resolved[rel_path] = cached

    return resolved


def ensure_quarto_brand_assets(
    root: Path,
    dest_brand_dir: Path,
    *,
    svgs: dict[str, str] | None = None,
    base_url: str = ASSETS_BASE_URL,
) -> Path:
    """Copy verified hosted SVG marks into dest/theme/brand for Quarto HTML builds."""
    subset = (
        {k: BRAND_SVGS[k] for k in ("atlas-icon-minerals.svg", "atlas-wordmark.svg")}
        if svgs is None
        else svgs
    )
    cached = ensure_cached_assets(root, subset, base_url=base_url)
    dest_brand_dir.mkdir(parents=True, exist_ok=True)
    for rel_path, src in cached.items():
        shutil.copyfile(src, dest_brand_dir / Path(rel_path).name)
    return dest_brand_dir


def _hex_to_rgb01(hex_color: str) -> tuple[float, float, float]:
    h = hex_color.lstrip("#")
    if len(h) == 3:
        h = "".join(ch * 2 for ch in h)
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0)


def _svg_path_to_pdf_ops(d: str) -> str:
    tokens = _SVG_TOKEN.findall(d)
    ops: list[str] = []
    i = 0
    cmd = ""
    cx = cy = sx = sy = 0.0

    def num() -> float:
        nonlocal i
        v = float(tokens[i])
        i += 1
        return v

    def fmt(v: float) -> str:
        s = f"{v:.4f}".rstrip("0").rstrip(".")
        return "0" if s in ("", "-0") else s

    while i < len(tokens):
        tok = tokens[i]
        if tok[0].isalpha():
            cmd = tok
            i += 1
            if cmd in ("Z", "z"):
                ops.append("h")
                cx, cy = sx, sy
                continue
        if cmd == "M":
            cx, cy = num(), num()
            sx, sy = cx, cy
            ops.append(f"{fmt(cx)} {fmt(cy)} m")
            cmd = "L"
        elif cmd == "m":
            cx += num()
            cy += num()
            sx, sy = cx, cy
            ops.append(f"{fmt(cx)} {fmt(cy)} m")
            cmd = "l"
        elif cmd == "L":
            cx, cy = num(), num()
            ops.append(f"{fmt(cx)} {fmt(cy)} l")
        elif cmd == "l":
            cx += num()
            cy += num()
            ops.append(f"{fmt(cx)} {fmt(cy)} l")
        elif cmd == "H":
            cx = num()
            ops.append(f"{fmt(cx)} {fmt(cy)} l")
        elif cmd == "h":
            cx += num()
            ops.append(f"{fmt(cx)} {fmt(cy)} l")
        elif cmd == "V":
            cy = num()
            ops.append(f"{fmt(cx)} {fmt(cy)} l")
        elif cmd == "v":
            cy += num()
            ops.append(f"{fmt(cx)} {fmt(cy)} l")
        elif cmd == "C":
            x1, y1, x2, y2, cx, cy = num(), num(), num(), num(), num(), num()
            ops.append(f"{fmt(x1)} {fmt(y1)} {fmt(x2)} {fmt(y2)} {fmt(cx)} {fmt(cy)} c")
        elif cmd == "c":
            x1, y1 = cx + num(), cy + num()
            x2, y2 = cx + num(), cy + num()
            cx, cy = cx + num(), cy + num()
            ops.append(f"{fmt(x1)} {fmt(y1)} {fmt(x2)} {fmt(y2)} {fmt(cx)} {fmt(cy)} c")
        elif cmd == "Q":
            qx, qy, ex, ey = num(), num(), num(), num()
            x1, y1 = cx + (2.0 / 3.0) * (qx - cx), cy + (2.0 / 3.0) * (qy - cy)
            x2, y2 = ex + (2.0 / 3.0) * (qx - ex), ey + (2.0 / 3.0) * (qy - ey)
            cx, cy = ex, ey
            ops.append(f"{fmt(x1)} {fmt(y1)} {fmt(x2)} {fmt(y2)} {fmt(cx)} {fmt(cy)} c")
        else:
            raise ValueError(f"Unsupported SVG path command {cmd!r}")

    return "\n".join(ops)


def svg_paths_to_pdf(svg_text: str, fill_override: str | None = None) -> bytes:
    """Convert a path-only SVG (such as hosted wordmarks) into a transparent vector PDF."""
    root_el = ET.fromstring(svg_text)
    vb = [float(v) for v in root_el.attrib["viewBox"].split()]
    vx, vy, vw, vh = vb

    default_fill = fill_override or "#e8e0d0"
    for g in root_el.iter():
        if fill_override is None and "fill" in g.attrib and g.attrib["fill"].startswith("#"):
            default_fill = g.attrib["fill"]
            break

    r, g_col, b = _hex_to_rgb01(fill_override or default_fill)
    stream_lines = [
        "q",
        f"1 0 0 -1 {-vx:.4f} {vh + vy:.4f} cm",
        f"{r:.6f} {g_col:.6f} {b:.6f} rg",
    ]
    for el in root_el.iter():
        if el.tag.endswith("path") and "d" in el.attrib:
            stream_lines.append(_svg_path_to_pdf_ops(el.attrib["d"]))
            stream_lines.append("f")
    stream_lines.append("Q")
    stream = ("\n".join(stream_lines) + "\n").encode("ascii")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        f"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 {vw:.4f} {vh:.4f}] /Contents 4 0 R /Resources << >> >>\nendobj\n".encode("ascii"),
        f"4 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"endstream\nendobj\n",
    ]

    out = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: list[int] = []
    for obj in objects:
        offsets.append(len(out))
        out.extend(obj)
    xref_pos = len(out)
    out.extend(f"xref\n0 {len(objects) + 1}\n0000000000 65535 f \n".encode("ascii"))
    for off in offsets:
        out.extend(f"{off:010d} 00000 n \n".encode("ascii"))
    out.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\nstartxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(out)


def _find_headless_chrome() -> str | None:
    candidates = [
        os.environ.get("CHROME_BIN", ""),
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        shutil.which("google-chrome") or "",
        shutil.which("chromium") or "",
        shutil.which("chromium-browser") or "",
    ]
    ms_cache = Path.home() / "Library" / "Caches" / "ms-playwright"
    if ms_cache.is_dir():
        shells = sorted(ms_cache.glob("chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell"))
        if shells:
            candidates.append(str(shells[-1]))
    for cand in candidates:
        if cand and Path(cand).is_file():
            return cand
    return None


def _convert_svg_to_pdf(svg_path: Path, pdf_path: Path) -> None:
    svg_text = svg_path.read_text(encoding="utf-8")
    needs_browser = any(tag in svg_text for tag in ("<linearGradient", "<radialGradient", "<filter"))
    if not needs_browser:
        pdf_path.write_bytes(svg_paths_to_pdf(svg_text))
        return

    chrome = _find_headless_chrome()
    if chrome is None:
        raise RuntimeError(f"Headless Chrome/Chromium is required to convert {svg_path.name} to PDF")

    root_el = ET.fromstring(svg_text)
    vb = [float(v) for v in root_el.attrib.get("viewBox", "0 0 1024 1024").split()]
    w_px, h_px = int(round(vb[2])), int(round(vb[3]))

    html_path = pdf_path.with_suffix(".render.html")
    staging_pdf = pdf_path.with_suffix(f".{os.getpid()}.tmp.pdf")
    html_path.write_text(
        f"""<!doctype html><html><head><meta charset="utf-8"><style>
@page {{ size: {w_px}px {h_px}px; margin: 0; }}
html, body {{ margin: 0; padding: 0; width: {w_px}px; height: {h_px}px; background: transparent; overflow: hidden; }}
svg {{ display: block; width: {w_px}px; height: {h_px}px; }}
</style></head><body>{svg_text}</body></html>""",
        encoding="utf-8",
    )
    try:
        subprocess.run(
            [
                chrome,
                "--headless",
                "--disable-gpu",
                "--no-pdf-header-footer",
                f"--print-to-pdf={staging_pdf}",
                html_path.resolve().as_uri(),
            ],
            check=True,
            capture_output=True,
        )
        staging_pdf.replace(pdf_path)
    finally:
        html_path.unlink(missing_ok=True)
        staging_pdf.unlink(missing_ok=True)


def ensure_latex_assets(
    root: Path,
    dest: Path,
    *,
    svgs: dict[str, str] | None = None,
    fonts: dict[str, str] | None = None,
    base_url: str = ASSETS_BASE_URL,
) -> tuple[Path, Path]:
    """Verify hosted brand SVGs and fonts, convert SVGs to PDFs in _build/brand/pdf, and copy into dest/latex/."""
    svg_pins = BRAND_SVGS if svgs is None else svgs
    font_pins = LATEX_FONTS if fonts is None else fonts

    cached_svgs = ensure_cached_assets(root, svg_pins, base_url=base_url)
    cached_fonts = ensure_cached_assets(root, font_pins, base_url=base_url)

    pdf_cache = root / "_build" / "brand" / "pdf"
    pdf_cache.mkdir(parents=True, exist_ok=True)
    target_brand = dest / "latex" / "brand"
    target_fonts = dest / "latex" / "fonts"
    target_brand.mkdir(parents=True, exist_ok=True)
    target_fonts.mkdir(parents=True, exist_ok=True)

    for rel_path, src_svg in cached_svgs.items():
        stem = Path(rel_path).stem
        digest_tag = svg_pins[rel_path][:12]
        cached_pdf = pdf_cache / f"{stem}.{digest_tag}.pdf"
        if not cached_pdf.is_file():
            _convert_svg_to_pdf(src_svg, cached_pdf)
        shutil.copyfile(cached_pdf, target_brand / f"{stem}.pdf")

        if stem in ("sternbild-wordmark", "atlas-wordmark"):
            ink_pdf = pdf_cache / f"{stem}-ink.{digest_tag}.pdf"
            if not ink_pdf.is_file():
                ink_pdf.write_bytes(svg_paths_to_pdf(src_svg.read_text(encoding="utf-8"), fill_override="#12110f"))
            shutil.copyfile(ink_pdf, target_brand / f"{stem}-ink.pdf")

    for rel_path, src_font in cached_fonts.items():
        shutil.copyfile(src_font, target_fonts / Path(rel_path).name)

    return target_brand, target_fonts
