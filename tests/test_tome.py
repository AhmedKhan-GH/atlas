import io
from pathlib import Path

import pytest
import yaml

import atlas.assets as assets
from atlas.notes import load_notes, read_volume, volume_paths
from atlas.tome import assemble, chapter_overview, resolve_cover_key


def _make_fixture_assets(folder: Path) -> tuple[dict[str, bytes], dict[str, str], dict[str, str]]:
    (folder / "fonts").mkdir(parents=True, exist_ok=True)
    svg_data = (
        b'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
        b'<g fill="#e8e0d0"><path d="M0 0H100V100H0Z"/></g></svg>'
    )
    font_data = b"fake-plex-ttf"
    payloads: dict[str, bytes] = {}
    svg_hashes: dict[str, str] = {}
    for name in ("sternbild-logo.svg", "sternbild-wordmark.svg", "atlas-icon-minerals.svg", "atlas-wordmark.svg"):
        (folder / name).write_bytes(svg_data)
        payloads[name] = svg_data
        svg_hashes[name] = assets.sha256_bytes(svg_data)
    (folder / "fonts" / "IBMPlexSansCondensed-Regular.ttf").write_bytes(font_data)
    payloads["fonts/IBMPlexSansCondensed-Regular.ttf"] = font_data
    font_hashes = {"fonts/IBMPlexSansCondensed-Regular.ttf": assets.sha256_bytes(font_data)}
    return payloads, svg_hashes, font_hashes


def test_tome_composes_cover_and_stages_hosted_brand_assets(tmp_path, monkeypatch):
    _, svg_hashes, font_hashes = _make_fixture_assets(tmp_path / "asset-mirror")
    monkeypatch.setattr(assets, "BRAND_SVGS", svg_hashes)
    monkeypatch.setattr(assets, "LATEX_FONTS", font_hashes)
    monkeypatch.setenv("STERNBILD_ASSETS_DIR", str(tmp_path / "asset-mirror"))

    (tmp_path / "quarto").mkdir()
    (tmp_path / "quarto" / "tome.yml").write_text(
        "format:\n  pdf:\n    include-in-header: latex/preamble.tex\n", encoding="utf-8"
    )
    (tmp_path / "latex" / "covers" / "figures").mkdir(parents=True)
    (tmp_path / "latex" / "preamble.tex").write_text("% preamble\n", encoding="utf-8")
    (tmp_path / "latex" / "frontmatter.tex").write_text("% cover and lockup\n", encoding="utf-8")
    (tmp_path / "latex" / "covers" / "figures" / "algebra.pdf").write_bytes(b"%PDF-1.4 figure")
    (tmp_path / "volumes").mkdir()
    (tmp_path / "volumes" / "book.yml").write_text(
        "title: Algebra from Arithmetic to Tensors\ncover: algebra\n"
        "frontmatter:\n  series: Mathematics\n  short_title: Algebra\n  subtitle: from Arithmetic to Tensors\n"
        "  edition: First Edition\n  status: Draft\n  display_date: November 2026\n  notice: Draft notice.\n"
        "chapters:\n  - title: One\n    notes: [first]\n", encoding="utf-8"
    )
    (tmp_path / "notes").mkdir()
    (tmp_path / "notes" / "first.qmd").write_text(
        "---\nid: first\ntitle: First\ntype: concept\n---\n\nBody.\n", encoding="utf-8"
    )

    dest = assemble(tmp_path, read_volume(tmp_path / "volumes" / "book.yml"))
    config = yaml.safe_load((dest / "_quarto.yml").read_text(encoding="utf-8"))

    assert (dest / "latex" / "covers" / "figures" / "algebra.pdf").read_bytes() == b"%PDF-1.4 figure"
    assert config["format"]["pdf"]["include-in-header"] == [
        "latex/preamble.tex", "latex/metadata.tex", "latex/frontmatter.tex"
    ]
    metadata = (dest / "latex" / "metadata.tex").read_text(encoding="utf-8")
    assert "\\newcommand{\\AtlasShortTitle}{Algebra}" in metadata
    assert "\\newcommand{\\AtlasCoverFigure}{latex/covers/figures/algebra.pdf}" in metadata
    assert "\\newcommand{\\AtlasCoverTitleX}{51.866}" in metadata
    assert (dest / "latex" / "fonts" / "IBMPlexSansCondensed-Regular.ttf").read_bytes() == b"fake-plex-ttf"
    for pdf_name in (
        "sternbild-logo.pdf",
        "sternbild-wordmark.pdf",
        "sternbild-wordmark-ink.pdf",
        "atlas-icon-minerals.pdf",
        "atlas-wordmark.pdf",
        "atlas-wordmark-ink.pdf",
    ):
        assert (dest / "latex" / "brand" / pdf_name).read_bytes().startswith(b"%PDF-1.4")


def test_ensure_cached_assets_rejects_sha256_mismatch(tmp_path, monkeypatch):
    _, svg_hashes, _ = _make_fixture_assets(tmp_path / "asset-mirror")
    (tmp_path / "asset-mirror" / "atlas-wordmark.svg").write_bytes(b"corrupted")
    monkeypatch.setenv("STERNBILD_ASSETS_DIR", str(tmp_path / "asset-mirror"))

    with pytest.raises(ValueError, match="SHA256 mismatch"):
        assets.ensure_cached_assets(tmp_path, svg_hashes)

    assert not (tmp_path / "_build" / "brand" / "atlas-wordmark.svg").exists()


def test_ensure_cached_assets_downloads_and_reuses_cache(tmp_path, monkeypatch):
    payloads, svg_hashes, _ = _make_fixture_assets(tmp_path / "remote-data")
    monkeypatch.delenv("STERNBILD_ASSETS_DIR", raising=False)
    requested: list[str] = []

    class _Response(io.BytesIO):
        def __enter__(self):
            return self

        def __exit__(self, *exc):
            self.close()

    def fake_urlopen(url: str, timeout: int = 30):
        requested.append(url)
        rel = url.removeprefix(f"{assets.ASSETS_BASE_URL}/")
        return _Response(payloads[rel])

    monkeypatch.setattr(assets.urllib.request, "urlopen", fake_urlopen)

    first = assets.ensure_cached_assets(tmp_path, svg_hashes)
    assert requested == [f"{assets.ASSETS_BASE_URL}/{name}" for name in svg_hashes]
    assert all(p.is_file() for p in first.values())

    second = assets.ensure_cached_assets(tmp_path, svg_hashes)
    assert len(requested) == len(svg_hashes)
    assert first == second


def test_every_figure_has_matching_web_svg_and_print_pdf():
    root = Path(__file__).resolve().parent.parent
    web_figures = {path.stem for path in (root / "web" / "public" / "covers" / "figures").glob("*.svg")}
    print_figures = {path.stem for path in (root / "latex" / "covers" / "figures").glob("*.pdf")}
    assert print_figures == web_figures
    assert len(web_figures) >= 8


def test_frontmatter_composes_cover_and_uses_hosted_brand_lockups():
    root = Path(__file__).resolve().parent.parent
    frontmatter = (root / "latex" / "frontmatter.tex").read_text(encoding="utf-8")
    preamble = (root / "latex" / "preamble.tex").read_text(encoding="utf-8")
    assert "\\AtlasCoverFigure" in frontmatter
    assert "latex/brand/sternbild-logo.pdf" in frontmatter
    assert "latex/brand/sternbild-wordmark-ink.pdf" in frontmatter
    assert "latex/brand/atlas-icon-minerals.pdf" in frontmatter
    assert "latex/brand/atlas-wordmark-ink.pdf" in frontmatter
    assert "latex/brand/sternbild-wordmark.pdf" in frontmatter
    assert "latex/brand/atlas-wordmark.pdf" in frontmatter
    assert "THE STERNBILD ORGANIZATION" not in frontmatter
    assert "PROJECT ATLAS" not in frontmatter
    assert "sternbild-seal-lit" not in frontmatter + preamble


def test_every_volume_resolves_a_cover_figure_and_complete_frontmatter():
    root = Path(__file__).resolve().parent.parent
    for vol_path in volume_paths(root):
        volume = read_volume(vol_path)
        assert resolve_cover_key(root, volume) is not None
        assert volume.frontmatter is not None
        assert volume.frontmatter.short_title
        assert volume.frontmatter.subtitle.startswith("from ")


def test_publisher_page_uses_only_template_macros():
    root = Path(__file__).resolve().parent.parent
    frontmatter = (root / "latex" / "frontmatter.tex").read_text(encoding="utf-8")
    for name in ("AtlasSeries", "AtlasShortTitle", "AtlasSubtitle", "AtlasEdition", "AtlasStatus", "AtlasDisplayDate", "AtlasNotice", "AtlasFullTitle"):
        assert f"\\{name}" in frontmatter
    assert "Published by Sternbild Organization, Inc." in frontmatter
    assert "The Sternbild Organization" not in frontmatter
    assert "{\\fontsize{11}{14}\\selectfont Sternbild Organization}" in frontmatter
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
