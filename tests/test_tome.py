from pathlib import Path

import yaml

from atlas.notes import read_volume
from atlas.tome import assemble


def test_tome_uses_the_volumes_landing_page_cover(tmp_path):
    (tmp_path / "quarto").mkdir()
    (tmp_path / "quarto" / "tome.yml").write_text(
        "format:\n  pdf:\n    include-in-header: latex/preamble.tex\n", encoding="utf-8"
    )
    (tmp_path / "latex" / "covers").mkdir(parents=True)
    (tmp_path / "latex" / "preamble.tex").write_text("% preamble\n", encoding="utf-8")
    (tmp_path / "latex" / "frontmatter.tex").write_text("% cover and lockup\n", encoding="utf-8")
    (tmp_path / "latex" / "covers" / "book.pdf").write_bytes(b"current cover")
    (tmp_path / "volumes").mkdir()
    (tmp_path / "volumes" / "book.yml").write_text(
        "title: Book\nchapters:\n  - title: One\n    notes: [first]\n", encoding="utf-8"
    )
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "first.qmd").write_text(
        "---\nid: first\ntitle: First\ntype: concept\n---\n\nBody.\n", encoding="utf-8"
    )

    dest = assemble(tmp_path, read_volume(tmp_path / "volumes" / "book.yml"))
    config = yaml.safe_load((dest / "_quarto.yml").read_text(encoding="utf-8"))

    assert (dest / "latex" / "cover.pdf").read_bytes() == b"current cover"
    assert config["format"]["pdf"]["include-in-header"] == ["latex/preamble.tex", "latex/frontmatter.tex"]


def test_every_web_cover_has_a_vector_print_cover():
    root = Path(__file__).resolve().parent.parent
    web_covers = {path.stem for path in (root / "web" / "public" / "covers").glob("*.png")}
    print_covers = {path.stem for path in (root / "latex" / "covers").glob("*.pdf")}
    assert print_covers == web_covers


def test_frontmatter_uses_the_current_atlas_lockup():
    root = Path(__file__).resolve().parent.parent
    frontmatter = (root / "latex" / "frontmatter.tex").read_text(encoding="utf-8")
    preamble = (root / "latex" / "preamble.tex").read_text(encoding="utf-8")
    assert "latex/cover.pdf" in frontmatter
    assert "latex/sternbild-seal-lit.pdf" in frontmatter
    assert "latex/atlas-icon-minerals.pdf" in frontmatter
    assert "atlas-mark" not in frontmatter + preamble


def test_sternbild_display_is_reserved_for_lockups():
    root = Path(__file__).resolve().parent.parent
    uses = []
    for path in (root / "latex").glob("*.tex"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if "\\sternbilddisplay" in line and "\\newfontfamily" not in line:
                uses.append(line)
    assert len(uses) == 2
    assert any("THE STERNBILD ORGANIZATION" in line for line in uses)
    assert any("PROJECT ATLAS" in line for line in uses)
