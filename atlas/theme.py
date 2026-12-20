"""The look of the site: the Sternbild learn theme (as in Compass) added to the site's Quarto config, with the
central Sternbild 1.0.0 stylesheet referenced by URL and verified brand marks copied next to the pages."""

from __future__ import annotations

import shutil
from pathlib import Path

from .assets import ensure_quarto_brand_assets

STERNBILD_CSS = "https://sternbild-org.github.io/organization/design/1.0.0/sternbild.css"
THEME = "theme"
BRAND_ICON = f"{THEME}/brand/atlas-icon-minerals.svg"


def install_theme(root: Path, dest: Path) -> None:
    """Copy the Quarto theme files and verified hosted brand marks into the built site."""
    source = root / "quarto" / THEME
    if source.is_dir():
        shutil.copytree(source, dest / THEME)
    ensure_quarto_brand_assets(root, dest / THEME / "brand")


def apply_theme(config: dict) -> dict:
    """The config with the light Sternbild theme (dark on the toggle), the Atlas icon in the top bar and as the favicon."""
    config = dict(config)
    site = dict(config.get("website") or {})
    site["favicon"] = BRAND_ICON
    navbar = dict(site.get("navbar") or {})
    navbar.update({"logo": BRAND_ICON, "logo-alt": "Atlas", "pinned": False, "background": "light", "search": True})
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
