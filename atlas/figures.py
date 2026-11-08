"""Figures are scripts in figures/; each writes its picture to figures/out as SVG (site) and PDF (tome).

A figure script ends with:

    from atlas.figures import save
    save(fig, "gradient-descent-path")

and a note shows it with ![Caption](/figures/out/gradient-descent-path) (no extension: the site
picks the SVG, the tome the PDF).
"""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

OUT_ENV = "ATLAS_FIGURES_OUT"


def save(fig, name: str) -> None:
    out = Path(os.environ.get(OUT_ENV, "figures/out"))
    out.mkdir(parents=True, exist_ok=True)
    for ext in ("svg", "pdf"):
        fig.savefig(out / f"{name}.{ext}", bbox_inches="tight")


def render_all(root: Path) -> list[Path]:
    scripts = sorted((root / "figures").glob("*.py"))
    env = dict(os.environ, **{OUT_ENV: str(root / "figures" / "out"), "MPLBACKEND": "Agg"})
    for script in scripts:
        print(f"figure: {script.relative_to(root)}")
        subprocess.run([sys.executable, str(script)], check=True, cwd=root, env=env)
    return scripts
