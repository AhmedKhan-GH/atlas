"""Shared pieces of assembling a Quarto project under _build/ from the sources."""

from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

import yaml


def fresh_dir(path: Path) -> Path:
    """An empty folder at `path`; only ever used under _build/."""
    if "_build" not in path.parts:
        raise ValueError(f"refusing to clear {path}: not under _build/")
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


def copy_shared(root: Path, dest: Path) -> None:
    """Bibliography and rendered figures, which both the site and the tomes use."""
    bib = root / "references.bib"
    (dest / "references.bib").write_text(bib.read_text(encoding="utf-8") if bib.exists() else "", encoding="utf-8")
    for css in (root / "quarto").glob("*.css"):
        shutil.copyfile(css, dest / css.name)
    out = root / "figures" / "out"
    if out.is_dir():
        shutil.copytree(out, dest / "figures" / "out")


def has_references(root: Path) -> bool:
    bib = root / "references.bib"
    return bib.exists() and "@" in bib.read_text(encoding="utf-8")


def write_qmd(path: Path, front: dict, body: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    header = yaml.safe_dump(front, sort_keys=False, allow_unicode=True).strip()
    path.write_text(f"---\n{header}\n---\n\n{body.strip()}\n", encoding="utf-8")


def base_config(root: Path, name: str) -> dict:
    path = root / "quarto" / f"{name}.yml"
    return yaml.safe_load(path.read_text(encoding="utf-8")) or {}


def quarto() -> str:
    found = shutil.which("quarto") or str(Path.home() / ".local/bin/quarto")
    if not Path(found).exists():
        raise SystemExit("Quarto is not installed (https://quarto.org); it renders the site and the tomes.")
    return found


def run_quarto(*args: str) -> None:
    env = dict(os.environ)
    env["PATH"] = os.pathsep.join(["/Library/TeX/texbin", env.get("PATH", "")])
    subprocess.run([quarto(), *args], check=True, env=env)
