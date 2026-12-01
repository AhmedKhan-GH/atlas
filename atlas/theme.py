"""The look of the site: the Sternbild learn theme (as in Compass) added to the site's Quarto config, with the
central Sternbild 1.0.0 stylesheet referenced by URL and the local theme files copied next to the pages."""

from __future__ import annotations

import shutil
from pathlib import Path

STERNBILD_CSS = "https://ahmedkhan-gh.github.io/organization/design/1.0.0/sternbild.css"
THEME = "theme"


def install_theme(root: Path, dest: Path) -> None:
    """Copy the Quarto theme files into the built site."""
    source = root / "quarto" / THEME
    if source.is_dir():
        shutil.copytree(source, dest / THEME)


def apply_theme(config: dict) -> dict:
    """The config with the light Sternbild theme (dark on the toggle), the Atlas icon in the top bar and as the favicon."""
    config = dict(config)
    site = dict(config.get("website") or {})
    site["favicon"] = f"{THEME}/atlas-icon-minerals.svg"
    navbar = dict(site.get("navbar") or {})
    navbar.update({"logo": f"{THEME}/atlas-icon-minerals.svg", "logo-alt": "Atlas", "pinned": False, "background": "light", "search": True})
    site["navbar"] = navbar
    config["website"] = site
    html = dict((config.get("format") or {}).get("html") or {})
    existing = html.get("css") or []
    existing = [existing] if isinstance(existing, str) else list(existing)
    html["theme"] = {"light": [f"{THEME}/atlas-light.scss"], "dark": [f"{THEME}/atlas-dark.scss"]}
    html["css"] = [
        STERNBILD_CSS,
        f"{THEME}/themes/learn.css",
        f"{THEME}/themes/dark.css",
        f"{THEME}/atlas.css",
    ] + existing
    html["include-in-header"] = [f"{THEME}/head.html"]
    config["format"] = {**(config.get("format") or {}), "html": html}
    return config
