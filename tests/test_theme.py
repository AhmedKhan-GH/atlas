from pathlib import Path

from atlas.books import books_index
from atlas.theme import apply_theme, install_theme


def test_theme_adds_icon_favicon_and_css_before_existing_css():
    config = apply_theme({"website": {"title": "Atlas", "navbar": {"left": []}}, "format": {"html": {"theme": "cosmo", "css": "site.css"}}})
    assert config["website"]["favicon"] == config["website"]["navbar"]["logo"] == "theme/atlas-icon-minerals.svg"
    html = config["format"]["html"]
    assert set(html["theme"]) == {"light", "dark"}
    assert html["css"][-1] == "site.css" and "theme/atlas.css" in html["css"]


def test_vendored_release_and_theme_files_are_installed(tmp_path):
    root = Path(__file__).resolve().parent.parent
    install_theme(root, tmp_path)
    assert (tmp_path / "vendor/sternbild/1.0.0/sternbild.css").exists()
    assert (tmp_path / "vendor/sternbild/1.0.0/fonts/OFL-ibmplexsanscondensed.txt").exists()
    assert (tmp_path / "theme/atlas-icon-minerals.svg").exists()
    assert (tmp_path / "theme/fonts/AtlasDisplay-Regular.woff2").exists()


def test_shelf_links_can_be_prefixed_for_the_home_page():
    from atlas.notes import Volume
    from atlas.books import Shelf, ShelfBook
    volume = Volume(name="b", title="B", path=Path("b.yml"), chapters=[])
    front, body = books_index([volume], [Shelf("S", [ShelfBook("b")])], {}, prefix="books/", css="books.css")
    assert "(books/b.qmd)" in body and front["format"]["html"]["css"] == "books.css"
