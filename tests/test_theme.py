from pathlib import Path

from atlas.books import books_index
from atlas.theme import STERNBILD_CSS, apply_theme, install_theme


def test_theme_adds_icon_favicon_and_css_before_existing_css():
    config = apply_theme({"website": {"title": "Atlas", "navbar": {"left": []}}, "format": {"html": {"theme": "cosmo", "css": "site.css"}}})
    assert config["website"]["favicon"] == config["website"]["navbar"]["logo"] == "theme/atlas-icon-minerals.svg"
    html = config["format"]["html"]
    assert set(html["theme"]) == {"light", "dark"}
    assert html["css"] == [
        STERNBILD_CSS,
        "theme/themes/learn.css",
        "theme/themes/dark.css",
        "theme/atlas.css",
        "site.css",
    ]


def test_theme_files_are_installed_without_vendored_sternbild(tmp_path):
    root = Path(__file__).resolve().parent.parent
    install_theme(root, tmp_path)
    assert not (tmp_path / "vendor").exists()
    assert not (tmp_path / "theme/fonts").exists()
    assert (tmp_path / "theme/atlas-icon-minerals.svg").exists()
    assert (tmp_path / "theme/themes/learn.css").exists()
    assert (tmp_path / "theme/themes/dark.css").exists()
    atlas_css = (tmp_path / "theme/atlas.css").read_text(encoding="utf-8")
    assert "https://ahmedkhan-gh.github.io/organization/assets/fonts/AtlasDisplay-Regular.woff2" in atlas_css
    assert "https://ahmedkhan-gh.github.io/organization/assets/fonts/SternbildDisplay-Regular.woff2" in atlas_css
    assert "https://ahmedkhan-gh.github.io/organization/assets/fonts/IBMPlexSansCondensed-Regular.ttf" in atlas_css


def test_shelf_links_can_be_prefixed_for_the_home_page():
    from atlas.notes import Volume
    from atlas.books import Shelf, ShelfBook
    volume = Volume(name="b", title="B", path=Path("b.yml"), chapters=[])
    front, body = books_index([volume], [Shelf("S", [ShelfBook("b")])], {}, prefix="books/", css="books.css")
    assert "(books/b.qmd)" in body and front["format"]["html"]["css"] == "books.css"
