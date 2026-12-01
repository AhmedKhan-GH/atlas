"""A tome: one volume's reading order assembled into a Quarto book and rendered to PDF through LaTeX."""

from __future__ import annotations

import re
import shutil
from datetime import date
from pathlib import Path

import yaml

from .assets import cover_text_x, ensure_latex_assets
from .build import base_config, copy_shared, fresh_dir, has_references, write_qmd
from .notes import Note, Volume, load_notes, read_volume
from .text import (
    figures_relative_to,
    keep_contents_together,
    label_display_equations,
    links_to_refs,
    shift_headings,
    style_vocabulary,
    unnumber_headings,
)


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "chapter"


def latex_text(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
        "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(character, character) for character in text)


DEFAULT_VOLUME_COVERS: dict[str, str] = {
    "verilog-systemverilog": "rtl-design",
    "chip-design": "vlsi-design",
    "arithmetic-to-tensors": "algebra",
    "probability-and-statistics": "probability",
    "interpretability-and-alignment": "interpretability",
}


def resolve_cover_key(root: Path, volume: Volume) -> str | None:
    """Resolve the figure-only artwork key under latex/covers/figures/<key>.pdf."""
    figures_dir = root / "latex" / "covers" / "figures"
    for candidate in (volume.cover, volume.name, DEFAULT_VOLUME_COVERS.get(volume.name)):
        if candidate and (figures_dir / f"{candidate}.pdf").is_file():
            return candidate
    return None


def write_frontmatter_metadata(volume: Volume, dest: Path, cover_key: str) -> None:
    if volume.frontmatter is None:
        raise SystemExit(f"Volume {volume.name}: frontmatter metadata is required when a cover figure is present")
    title_x, subtitle_x = cover_text_x(
        volume.frontmatter.short_title,
        volume.frontmatter.subtitle,
        cover_key,
        volume.cover_overshoot,
    )
    values = {
        "AtlasSeries": volume.frontmatter.series,
        "AtlasShortTitle": volume.frontmatter.short_title,
        "AtlasSubtitle": volume.frontmatter.subtitle,
        "AtlasEdition": volume.frontmatter.edition,
        "AtlasStatus": volume.frontmatter.status,
        "AtlasDisplayDate": volume.frontmatter.display_date,
        "AtlasNotice": volume.frontmatter.notice,
        "AtlasFullTitle": volume.title,
    }
    lines = [f"\\newcommand{{\\{name}}}{{{latex_text(value)}}}" for name, value in values.items()]
    lines.append(f"\\newcommand{{\\AtlasCoverFigure}}{{latex/covers/figures/{cover_key}.pdf}}")
    lines.append(f"\\newcommand{{\\AtlasCoverTitleX}}{{{title_x}}}")
    lines.append(f"\\newcommand{{\\AtlasCoverSubtitleX}}{{{subtitle_x}}}")
    (dest / "latex" / "metadata.tex").write_text("\n".join(lines) + "\n", encoding="utf-8")


def note_section(note: Note, notes: dict[str, Note], titles: dict[str, str], summaries: dict[str, str]) -> str:
    """A note as a section of its chapter: its title is a level-2 heading anchored at sec-<id>, so other
    sections can cross-reference it by number."""
    lead = summaries.get(note.id, "")
    if lead:
        lead += "\n\n"
    labelled = style_vocabulary(keep_contents_together(label_display_equations(note.body, note.id)))
    body = unnumber_headings(shift_headings(links_to_refs(figures_relative_to(labelled, "../"), titles), 1))
    return f"## {note.title} {{#sec-{note.id}}}\n\n{lead}{body.strip()}\n"


def chapter_overview(chapter, notes: dict[str, Note]) -> str:
    """A linked list of the chapter's written sections before the first section begins."""
    if chapter.sections:
        entries = [(section.number, section.title, section.summary, section.id)
                   for section in chapter.sections if section.id in notes]
    else:
        entries = [("", notes[nid].title, "", nid) for nid in chapter.notes if nid in notes]
    if not entries:
        return ""
    lines = ["## Chapter overview {.unnumbered}", ""]
    lines += [f"{index}. [{number + ' ' if number else ''}{title}](#sec-{nid})" +
              (f": {summary}" if summary else "")
              for index, (number, title, summary, nid) in enumerate(entries, 1)]
    return "\n".join(lines) + "\n"


def assemble(root: Path, volume: Volume) -> Path:
    notes = load_notes(root)
    titles = {nid: notes[nid].title for c in volume.chapters for nid in c.notes}
    summaries = {section.id: section.summary for chapter in volume.chapters for section in chapter.sections}
    dest = fresh_dir(root / "_build" / "tome" / volume.name)
    copy_shared(root, dest)
    shutil.copytree(root / "latex", dest / "latex")
    cover_key = resolve_cover_key(root, volume)
    if cover_key is not None:
        ensure_latex_assets(root, dest)
        write_frontmatter_metadata(volume, dest, cover_key)

    write_qmd(dest / "index.qmd", {}, "# Preface {.unnumbered}\n\n" + (volume.preface or f"This volume collects {sum(len(c.notes) for c in volume.chapters)} notes from Atlas."))
    chapters = ["index.qmd"]
    for i, chapter in enumerate(volume.chapters, 1):
        name = f"chapters/{i:02d}-{slug(chapter.title)}.qmd"
        parts = [f"# {chapter.title}\n"]
        if chapter.opening:
            parts.append(chapter.opening + "\n")
        overview = chapter_overview(chapter, notes)
        if overview:
            parts.append(overview)
        parts += [note_section(notes[nid], notes, titles, summaries) for nid in chapter.notes]
        (dest / name).parent.mkdir(parents=True, exist_ok=True)
        (dest / name).write_text("\n".join(parts), encoding="utf-8")
        chapters.append(name)
    if has_references(root):
        (dest / "references.qmd").write_text("# References {.unnumbered}\n\n::: {#refs}\n:::\n", encoding="utf-8")
        chapters.append("references.qmd")

    config = base_config(root, "tome")
    if cover_key is not None:
        pdf = config["format"]["pdf"]
        headers = pdf.get("include-in-header", [])
        headers = [headers] if isinstance(headers, str) else headers
        pdf["include-in-header"] = [*headers, "latex/metadata.tex", "latex/frontmatter.tex"]
    config["project"] = {"type": "book", "output-dir": "_book"}
    config["book"] = {
        "title": volume.title,
        **({"subtitle": volume.subtitle} if volume.subtitle else {}),
        **({"author": volume.author} if volume.author else {}),
        "date": date.today().isoformat(),
        "output-file": volume.name,
        "chapters": chapters,
    }
    config["bibliography"] = "references.bib"
    (dest / "_quarto.yml").write_text(yaml.safe_dump(config, sort_keys=False, allow_unicode=True), encoding="utf-8")
    return dest


def load(root: Path, name: str) -> Volume:
    path = root / "volumes" / f"{name}.yml"
    if not path.exists():
        raise SystemExit(f"No volume {name}: expected {path.relative_to(root)}")
    return read_volume(path)
