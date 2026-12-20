from pathlib import Path

from atlas.books import books_index
from atlas.theme import BRAND_ICON, STERNBILD_CSS, apply_theme, install_theme


def test_theme_adds_icon_favicon_and_css_before_existing_css():
    config = apply_theme({"website": {"title": "Atlas", "navbar": {"left": []}}, "format": {"html": {"theme": "cosmo", "css": "site.css"}}})
    assert config["website"]["favicon"] == config["website"]["navbar"]["logo"] == BRAND_ICON
    html = config["format"]["html"]
    assert set(html["theme"]) == {"light", "dark"}
    assert html["css"] == [
        STERNBILD_CSS,
        "theme/themes/learn.css",
        "theme/themes/dark.css",
        "theme/atlas.css",
        "site.css",
    ]


def test_theme_files_are_installed_without_vendored_sternbild(tmp_path, monkeypatch):
    import atlas.assets as assets

    svg_mirror = tmp_path / "svg-mirror"
    svg_mirror.mkdir()
    fake_svg = b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><path d="M0 0H100V100H0Z"/></svg>'
    fake_pins = {}
    for name in ("atlas-icon-minerals.svg", "atlas-wordmark.svg"):
        (svg_mirror / name).write_bytes(fake_svg)
        fake_pins[name] = assets.sha256_bytes(fake_svg)
    monkeypatch.setattr(assets, "BRAND_SVGS", {**assets.BRAND_SVGS, **fake_pins})
    monkeypatch.setenv("STERNBILD_ASSETS_DIR", str(svg_mirror))

    root = Path(__file__).resolve().parent.parent
    fake_root = tmp_path / "repo"
    import shutil
    shutil.copytree(root / "quarto", fake_root / "quarto")
    dest = tmp_path / "site"
    install_theme(fake_root, dest)

    assert not (dest / "vendor").exists()
    assert not (dest / "theme/fonts").exists()
    assert (dest / "theme/brand/atlas-icon-minerals.svg").read_bytes() == fake_svg
    assert (dest / "theme/brand/atlas-wordmark.svg").read_bytes() == fake_svg
    assert (dest / "theme/themes/learn.css").exists()
    assert (dest / "theme/themes/dark.css").exists()
    atlas_css = (dest / "theme/atlas.css").read_text(encoding="utf-8")
    assert "https://sternbild-org.github.io/organization/assets/fonts/AtlasDisplay-Regular.woff2" in atlas_css
    assert "https://sternbild-org.github.io/organization/assets/fonts/SternbildDisplay-Regular.woff2" in atlas_css
    assert "https://sternbild-org.github.io/organization/assets/fonts/IBMPlexSansCondensed-Regular.ttf" in atlas_css


def test_shelf_links_can_be_prefixed_for_the_home_page():
    from atlas.notes import Volume
    from atlas.books import Shelf, ShelfBook
    volume = Volume(name="b", title="B", path=Path("b.yml"), chapters=[])
    front, body = books_index([volume], [Shelf("S", [ShelfBook("b")])], {}, prefix="books/", css="books.css")
    assert "(books/b.qmd)" in body and front["format"]["html"]["css"] == "books.css"
