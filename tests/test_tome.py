from pathlib import Path

import yaml

from atlas.notes import load_notes, read_volume
from atlas.tome import assemble, chapter_overview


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
        "title: Book\nfrontmatter:\n  series: Tests\n  short_title: Book\n  subtitle: from Examples to Tests\n"
        "  edition: First Edition\n  status: Draft\n  display_date: November 2026\n  notice: Draft notice.\n"
        "chapters:\n  - title: One\n    notes: [first]\n", encoding="utf-8"
    )
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "first.qmd").write_text(
        "---\nid: first\ntitle: First\ntype: concept\n---\n\nBody.\n", encoding="utf-8"
    )

    dest = assemble(tmp_path, read_volume(tmp_path / "volumes" / "book.yml"))
    config = yaml.safe_load((dest / "_quarto.yml").read_text(encoding="utf-8"))

    assert (dest / "latex" / "cover.pdf").read_bytes() == b"current cover"
    assert config["format"]["pdf"]["include-in-header"] == [
        "latex/preamble.tex", "latex/metadata.tex", "latex/frontmatter.tex"
    ]
    metadata = (dest / "latex" / "metadata.tex").read_text(encoding="utf-8")
    assert "\\newcommand{\\AtlasShortTitle}{Book}" in metadata
    assert "\\newcommand{\\AtlasNotice}{Draft notice.}" in metadata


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
    sternbild_uses = []
    atlas_uses = []
    for path in (root / "latex").glob("*.tex"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if "\\newfontfamily" in line:
                continue
            if "\\sternbilddisplay" in line:
                sternbild_uses.append(line)
            if "\\atlasdisplay" in line:
                atlas_uses.append(line)
    assert len(sternbild_uses) == 1
    assert "THE STERNBILD ORGANIZATION" in sternbild_uses[0]
    assert len(atlas_uses) == 1
    assert "PROJECT ATLAS" in atlas_uses[0]


def test_every_covered_volume_has_complete_frontmatter():
    root = Path(__file__).resolve().parent.parent
    for cover in (root / "web" / "public" / "covers").glob("*.png"):
        volume = read_volume(root / "volumes" / f"{cover.stem}.yml")
        assert volume.frontmatter is not None
        assert volume.frontmatter.short_title
        assert volume.frontmatter.subtitle.startswith("from ")


def test_publisher_page_uses_only_template_macros():
    root = Path(__file__).resolve().parent.parent
    frontmatter = (root / "latex" / "frontmatter.tex").read_text(encoding="utf-8")
    for name in ("AtlasSeries", "AtlasShortTitle", "AtlasSubtitle", "AtlasEdition", "AtlasStatus", "AtlasDisplayDate", "AtlasNotice", "AtlasFullTitle"):
        assert f"\\{name}" in frontmatter
    assert "Published by The Sternbild Organization" in frontmatter
    assert "Interpretability" not in frontmatter


def test_chapter_overview_links_sections_and_uses_rich_summaries():
    root = Path(__file__).resolve().parent.parent
    volume = read_volume(root / "volumes" / "interpretability-and-alignment.yml")
    overview = chapter_overview(volume.all_chapters[0], load_notes(root))
    assert overview.count("](#sec-ai-") == 5
    assert "Translate text into token vectors" in overview
    assert "Builds on" not in overview
    for chapter in volume.all_chapters[:3]:
        assert all(section.summary for section in chapter.sections)
