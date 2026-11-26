"""A tome: one volume's reading order assembled into a Quarto book and rendered to PDF through LaTeX."""

from __future__ import annotations

import re
import shutil
from datetime import date
from pathlib import Path

import yaml

from .build import base_config, copy_shared, fresh_dir, has_references, write_qmd
from .notes import Note, Volume, load_notes, read_volume
from .text import figures_relative_to, keep_contents_together, label_display_equations, links_to_refs, shift_headings, unnumber_headings


def slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "chapter"


def latex_text(text: str) -> str:
    replacements = {
        "\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
        "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}",
    }
    return "".join(replacements.get(character, character) for character in text)


def write_frontmatter_metadata(volume: Volume, dest: Path) -> None:
    if volume.frontmatter is None:
        raise SystemExit(f"Volume {volume.name}: frontmatter metadata is required when a cover is present")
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
    macros = "\n".join(f"\\newcommand{{\\{name}}}{{{latex_text(value)}}}" for name, value in values.items())
    (dest / "latex" / "metadata.tex").write_text(macros + "\n", encoding="utf-8")


def note_section(note: Note, notes: dict[str, Note], titles: dict[str, str]) -> str:
    """A note as a section of its chapter: its title is a level-2 heading anchored at sec-<id>, so other
    sections can cross-reference it by number."""
    lead = ""
    builds_on = [l.to for l in note.links if l.rel == "depends-on" and l.to in titles]
    if builds_on:
        refs = ", ".join(f"@sec-{t}" for t in builds_on)
        lead = f"*Builds on {refs}.*\n\n"
    labelled = keep_contents_together(label_display_equations(note.body, note.id))
    body = unnumber_headings(shift_headings(links_to_refs(figures_relative_to(labelled, "../"), titles), 1))
    return f"## {note.title} {{#sec-{note.id}}}\n\n{lead}{body.strip()}\n"


def assemble(root: Path, volume: Volume) -> Path:
    notes = load_notes(root)
    titles = {nid: notes[nid].title for c in volume.chapters for nid in c.notes}
    dest = fresh_dir(root / "_build" / "tome" / volume.name)
    copy_shared(root, dest)
    shutil.copytree(root / "latex", dest / "latex")
    cover = root / "latex" / "covers" / f"{volume.name}.pdf"
    if cover.exists():
        shutil.copyfile(cover, dest / "latex" / "cover.pdf")
        write_frontmatter_metadata(volume, dest)

    write_qmd(dest / "index.qmd", {}, "# Preface {.unnumbered}\n\n" + (volume.preface or f"This volume collects {sum(len(c.notes) for c in volume.chapters)} notes from Atlas."))
    chapters = ["index.qmd"]
    for i, chapter in enumerate(volume.chapters, 1):
        name = f"chapters/{i:02d}-{slug(chapter.title)}.qmd"
        parts = [f"# {chapter.title}\n"]
        if chapter.opening:
            parts.append(chapter.opening + "\n")
        parts += [note_section(notes[nid], notes, titles) for nid in chapter.notes]
        (dest / name).parent.mkdir(parents=True, exist_ok=True)
        (dest / name).write_text("\n".join(parts), encoding="utf-8")
        chapters.append(name)
    if has_references(root):
        (dest / "references.qmd").write_text("# References {.unnumbered}\n\n::: {#refs}\n:::\n", encoding="utf-8")
        chapters.append("references.qmd")

    config = base_config(root, "tome")
    if cover.exists():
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
