"""The Books section of the site (one page per volume and an index), and the tome view of a volume."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

from .notes import SHELVES, Chapter, Note, Section, SourceError, Volume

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


def section_line(section: Section, notes: dict[str, Note], chapter_sv_only: bool = False, languages: bool = True) -> str:
    """One section as one list line: number, language badges, title, sources, Compass tags and status."""
    title = esc(section.title)
    if section.id in notes:
        title = f"[{title}](../notes/{section.id}.qmd)"
    parts = [span("sec-num", section.number) if section.number else ""]
    if languages:
        parts += language_badges(section.sv_only or chapter_sv_only)
    parts.append(title)
    if section.sources:
        parts.append(span("sec-src", esc(section.sources)))
    parts += [span("sec-tag", esc(t)) for t in section.compass]
    if section.planned and section.id not in notes:
        parts.append(span("sec-planned", "planned"))
    return "- " + " ".join(p for p in parts if p)


def chapter_block(chapter: Chapter, notes: dict[str, Note], level: int, languages: bool = True) -> str:
    heading = f"{chapter.number}. {chapter.title}" if chapter.number is not None else chapter.title
    attrs = "{.chapter-sv}" if chapter.sv_only else ""
    out = [f"{'#' * level} {esc(heading)}" + (f" {attrs}" if attrs else "")]
    if chapter.sources:
        out.append(span("chapter-src", esc(chapter.sources)))
    if chapter.opening:
        out.append(chapter.opening)
    lines = [section_line(s, notes, chapter.sv_only, languages) for s in chapter.sections]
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
        if part.purpose:
            body.append(span("part-purpose", esc(part.purpose)))
        body += [chapter_block(c, notes, 3, volume.languages) for c in part.chapters]
    body += [chapter_block(c, notes, 2, volume.languages) for c in volume.chapters]
    return front, "\n\n".join(body)


@dataclass
class ShelfBook:
    name: str
    description: str = ""


@dataclass
class Shelf:
    title: str
    books: list[ShelfBook] = field(default_factory=list)


def read_shelves(path: Path) -> list[Shelf]:
    """The shelves of the Books page, in order. A book is a volume name, or a mapping with a name and a description."""
    if not path.exists():
        return []
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise SourceError(f"{path}: not valid YAML: {e}") from None
    if not isinstance(data, dict):
        raise SourceError(f"{path}: must be a mapping with a 'shelves' list")
    shelves = []
    for raw in data.get("shelves") or []:
        if not isinstance(raw, dict) or not raw.get("title"):
            raise SourceError(f"{path}: each shelf needs a title")
        books = []
        for item in raw.get("books") or []:
            if isinstance(item, str):
                books.append(ShelfBook(item))
            elif isinstance(item, dict) and item.get("name"):
                books.append(ShelfBook(str(item["name"]), " ".join(str(item.get("description") or "").split())))
            else:
                raise SourceError(f"{path}: each book on shelf '{raw['title']}' needs a name")
        shelves.append(Shelf(title=str(raw["title"]), books=books))
    return shelves


def shelves_path(root: Path) -> Path:
    return root / "volumes" / f"{SHELVES}.yml"


def chapter_count(volume: Volume) -> int:
    return len([c for c in volume.all_chapters if c.number is not None] or volume.all_chapters)


def written_sections(volume: Volume, notes: dict[str, Note]) -> int:
    """Sections whose note exists."""
    return sum(1 for s in volume.sections() if s.id in notes)


def plural(n: int, word: str) -> str:
    return f"{n} {word}" if n == 1 else f"{n} {word}s"


def size_label(volume: Volume) -> str:
    sections = volume.sections()
    if sections:
        return f"{plural(chapter_count(volume), 'chapter')} \u00b7 {plural(len(sections), 'section')}"
    chapters = [c for c in volume.all_chapters if c.number is not None] or volume.all_chapters
    return f"{plural(len(chapters), 'chapter')} \u00b7 {plural(sum(len(c.notes) for c in chapters), 'note')}"


def default_description(volume: Volume) -> str:
    """The first two sentences of the volume's preface, for a book the shelf file gives no description."""
    text = " ".join(volume.preface.split())
    return " ".join(re.split(r"(?<=[.!?])\s+", text)[:2])


def book_card(volume: Volume, notes: dict[str, Note], description: str = "", prefix: str = "") -> str:
    out = ["::: {.book-card}", f"[{esc(volume.title)}]({prefix}{volume.name}.qmd){{.book-title}}"]
    text = description or default_description(volume)
    if text:
        out.append(span("book-text", esc(text)))
    out.append(span("book-size", size_label(volume)))
    total = len(volume.sections())
    if total:
        done = written_sections(volume, notes)
        out.append(f'::: {{.book-progress role="img" aria-label="{done} of {total} sections written"}}\n'
                   f'::: {{.book-bar}}\n::: {{.book-fill style="width: {100 * done / total:.1f}%"}}\n:::\n:::\n:::')
        out.append(span("book-progress-label", f"{done} of {total} sections written"))
    out.append(":::")
    return "\n\n".join(out)


def books_index(volumes: list[Volume], shelves: list[Shelf] | None = None, notes: dict[str, Note] | None = None,
                prefix: str = "", css: str = BOOKS_CSS) -> tuple[dict, str]:
    """The shelf page: each shelf as a heading over cards for its books. A volume not on a shelf has its own
    page but no card."""
    front = {"title": "Books", "toc": False, "format": {"html": {"css": css}}}
    by_name = {v.name: v for v in volumes}
    notes = notes or {}
    blocks = []
    for shelf in shelves or []:
        cards = [book_card(by_name[b.name], notes, b.description, prefix) for b in shelf.books if b.name in by_name]
        if cards:
            blocks.append(f"## {esc(shelf.title)} {{.unnumbered}}\n\n::: {{.shelf}}\n\n" + "\n\n".join(cards) + "\n\n:::")
    if not blocks:
        return front, "No books yet. Add a volume to `volumes/` and list it in `volumes/shelves.yml`; see the README for the format."
    return front, "\n\n".join(blocks)


def tome_volume(volume: Volume) -> Volume | None:
    """The volume as a tome can print it: only sections that have notes. Volumes in the original format
    pass through unchanged; a volume with nothing written yet gives None."""
    if not volume.parts:
        return volume
    chapters = []
    for chapter in volume.all_chapters:
        written = [s.id for s in chapter.sections if not s.planned]
        if written or chapter.notes:
            chapters.append(Chapter(title=chapter.title, notes=chapter.notes + written, opening=chapter.opening,
                                    number=chapter.number, sources=chapter.sources, sections=chapter.sections))
    if not chapters:
        return None
    return Volume(name=volume.name, title=volume.title, path=volume.path, chapters=chapters,
                  subtitle=volume.subtitle, author=volume.author, preface=volume.preface,
                  frontmatter=volume.frontmatter, cover=volume.cover, cover_overshoot=volume.cover_overshoot)
