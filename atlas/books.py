"""The Books section of the site (one page per volume and an index), and the tome view of a volume."""

from __future__ import annotations

import re

from .notes import Chapter, Note, Section, Volume

BOOKS_CSS = "../books.css"
SPECIAL = re.compile(r"([\\`*_{}\[\]<>#|])")


def esc(text: str) -> str:
    """Markdown-escape text that is meant to be read literally."""
    return SPECIAL.sub(r"\\\1", text)


def span(cls: str, text: str) -> str:
    return f"[{text}]{{.{cls}}}"


def language_badges(sv_only: bool) -> list[str]:
    """The languages a section covers: SystemVerilog alone, or Verilog with SystemVerilog alongside."""
    return [span("lang .lang-sv", "SV")] if sv_only else [span("lang .lang-v", "V"), span("lang .lang-sv", "SV")]


def section_line(section: Section, notes: dict[str, Note], chapter_sv_only: bool = False) -> str:
    """One section as one list line: number, language badges, title, sources, Compass tags and status."""
    title = esc(section.title)
    if section.id in notes:
        title = f"[{title}](../notes/{section.id}.qmd)"
    parts = [span("sec-num", section.number) if section.number else ""]
    parts += language_badges(section.sv_only or chapter_sv_only)
    parts.append(title)
    if section.sources:
        parts.append(span("sec-src", esc(section.sources)))
    parts += [span("sec-tag", esc(t)) for t in section.compass]
    if section.planned and section.id not in notes:
        parts.append(span("sec-planned", "planned"))
    return "- " + " ".join(p for p in parts if p)


def chapter_block(chapter: Chapter, notes: dict[str, Note], level: int) -> str:
    heading = f"{chapter.number}. {chapter.title}" if chapter.number is not None else chapter.title
    attrs = "{.chapter-sv}" if chapter.sv_only else ""
    out = [f"{'#' * level} {esc(heading)}" + (f" {attrs}" if attrs else "")]
    if chapter.sources:
        out.append(span("chapter-src", esc(chapter.sources)))
    if chapter.opening:
        out.append(chapter.opening)
    lines = [section_line(s, notes, chapter.sv_only) for s in chapter.sections]
    lines += [f"- [{esc(notes[n].title)}](../notes/{n}.qmd)" for n in chapter.notes if n in notes]
    if lines:
        out.append("\n".join(lines))
    return "\n\n".join(out)


def sources_table(volume: Volume) -> str:
    rows = ["| Code | Book |", "|---|---|"] + [f"| {s.code} | {s.reference.replace('|', chr(92) + '|')} |" for s in volume.sources]
    return "\n".join(rows) + '\n\n: {tbl-colwidths="[8,92]"}'


def book_page(volume: Volume, notes: dict[str, Note]) -> tuple[dict, str]:
    front = {"title": volume.title}
    if volume.subtitle:
        front["subtitle"] = volume.subtitle
    front["toc-depth"] = 3
    front["toc-expand"] = True
    front["format"] = {"html": {"css": BOOKS_CSS}}
    body = []
    if volume.preface:
        body.append(volume.preface)
    if volume.sources:
        body.append("## Sources {.unnumbered}\n\n" + sources_table(volume))
    if volume.reading:
        body.append(volume.reading)
    for part in volume.parts:
        if part.number:
            body.append(f"## Part {part.number}. {esc(part.title)} {{#part-{part.number.lower()}}}")
        else:
            body.append(f"## {esc(part.title)} {{#{re.sub(r'[^a-z0-9]+', '-', part.title.lower()).strip('-')}}}")
        body += [chapter_block(c, notes, 3) for c in part.chapters]
    body += [chapter_block(c, notes, 2) for c in volume.chapters]
    return front, "\n\n".join(body)


def counts(volume: Volume) -> str:
    chapters = [c for c in volume.all_chapters if c.number is not None] or volume.all_chapters
    sections = volume.sections()
    planned = sum(1 for s in sections if s.planned)
    text = f"{len(chapters)} chapters"
    if sections:
        text += f", {len(sections)} sections"
        text += f", {planned} planned" if planned else ""
    else:
        text += f", {sum(len(c.notes) for c in chapters)} notes"
    return text


def books_index(volumes: list[Volume]) -> tuple[dict, str]:
    front = {"title": "Books", "format": {"html": {"css": BOOKS_CSS}}}
    if not volumes:
        return front, "No books yet. Add one to `volumes/`; see the README for the format."
    items = []
    for v in volumes:
        items.append(f"- [{esc(v.title)}]({v.name}.qmd) {span('sec-src', counts(v))}")
    return front, "Each book lists its chapters and sections in the order you read them. A section marked planned has not been written yet.\n\n" + "\n".join(items)


def tome_volume(volume: Volume) -> Volume | None:
    """The volume as a tome can print it: only sections that have notes. Volumes in the original format
    pass through unchanged; a volume with nothing written yet gives None."""
    if not volume.parts:
        return volume
    chapters = []
    for chapter in volume.all_chapters:
        written = [s.id for s in chapter.sections if not s.planned]
        if written or chapter.notes:
            chapters.append(Chapter(title=chapter.title, notes=chapter.notes + written, opening=chapter.opening))
    if not chapters:
        return None
    return Volume(name=volume.name, title=volume.title, path=volume.path, chapters=chapters,
                  subtitle=volume.subtitle, author=volume.author, preface=volume.preface)
