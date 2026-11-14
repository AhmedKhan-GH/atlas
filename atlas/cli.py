"""atlas check | figures | site [--preview] | tome [VOLUME...] | build"""

from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

from . import figures, site, tome
from .books import tome_volume
from .build import run_quarto
from .check import check
from .notes import volume_paths


def root_dir() -> Path:
    here = Path.cwd()
    for p in [here, *here.parents]:
        if (p / "notes").is_dir() and (p / "quarto").is_dir():
            return p
    raise SystemExit("Run atlas inside the Atlas repository (no notes/ and quarto/ folders found).")


def cmd_check(root: Path) -> bool:
    problems = check(root)
    for p in problems:
        print(p, file=sys.stderr)
    print("check: ok" if not problems else f"check: {len(problems)} problem(s)")
    return not problems


def cmd_site(root: Path, preview: bool) -> None:
    dest = site.assemble(root)
    if preview:
        run_quarto("preview", str(dest))
    else:
        run_quarto("render", str(dest))
        print(f"site: {dest / '_site' / 'index.html'}")


def cmd_tome(root: Path, names: list[str]) -> None:
    names = names or [p.stem for p in volume_paths(root)]
    if not names:
        print("tome: no volumes in volumes/")
    for name in names:
        volume = tome_volume(tome.load(root, name))
        if volume is None:
            print(f"tome: skipping {name}, none of its sections is written yet")
            continue
        dest = tome.assemble(root, volume)
        run_quarto("render", str(dest), "--to", "pdf")
        pdf = dest / "_book" / f"{name}.pdf"
        final = root / "_build" / f"{name}.pdf"
        shutil.copyfile(pdf, final)
        print(f"tome: {final}")


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="atlas", description="Build Atlas from notes/ and volumes/.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("check", help="find broken links, unknown types and misnamed notes")
    sub.add_parser("figures", help="run every figures/*.py script")
    p_site = sub.add_parser("site", help="assemble and render the browsable site")
    p_site.add_argument("--preview", action="store_true", help="serve it locally and rebuild on change")
    p_tome = sub.add_parser("tome", help="assemble and render volumes to PDF")
    p_tome.add_argument("volumes", nargs="*", help="volume names (default: all in volumes/)")
    sub.add_parser("build", help="check, figures, site and every tome")
    args = parser.parse_args(argv)

    root = root_dir()
    if args.command == "check":
        sys.exit(0 if cmd_check(root) else 1)
    if args.command == "figures":
        figures.render_all(root)
    elif args.command == "site":
        cmd_site(root, args.preview)
    elif args.command == "tome":
        cmd_tome(root, args.volumes)
    elif args.command == "build":
        if not cmd_check(root):
            sys.exit(1)
        figures.render_all(root)
        cmd_site(root, preview=False)
        cmd_tome(root, [])
