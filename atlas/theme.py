"""The look of the site: the Sternbild learn theme (as in Compass) added to the site's Quarto config, with the
vendored release, the theme files and the Atlas icon copied next to the pages."""

from __future__ import annotations

import shutil
from pathlib import Path

VENDOR = "vendor/sternbild/1.0.0"
THEME = "theme"


def install_theme(root: Path, dest: Path) -> None:
    """Copy the vendored release and the theme files into the built site."""
    for name in ("vendor", THEME):
        source = root / "quarto" / name
        if source.is_dir():
            shutil.copytree(source, dest / name)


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
    html["css"] = [f"{VENDOR}/sternbild.css", f"{VENDOR}/themes/learn.css", f"{VENDOR}/themes/dark.css",
                   f"{THEME}/atlas.css"] + existing
    html["include-in-header"] = [f"{THEME}/head.html"]
    config["format"] = {**(config.get("format") or {}), "html": html}
    return config
