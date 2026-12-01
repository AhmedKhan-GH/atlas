"""Reading the sources: notes (one .qmd per idea) and volumes (a tome's reading order)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

TYPES = ("concept", "method", "result", "person", "project", "decision", "source")
RELATIONS = ("depends-on", "refines", "contradicts", "example-of", "part-of", "see-also")
SECTION_STATUSES = ("planned", "draft", "written")
ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
FRONT = re.compile(r"\A---\n(.*?)\n---[ \t]*\n?(.*)\Z", re.S)
# A link to another note is a plain relative link to its file: [text](note-id.qmd) or (note-id.qmd#part).
NOTE_LINK = re.compile(r"\]\(([a-z0-9][a-z0-9-]*)\.qmd(#[^)\s]*)?\)")


SHELVES = "shelves"


class SourceError(ValueError):
    """A note or volume that can't be read."""


@dataclass
class Link:
    to: str
    rel: str


@dataclass
class Note:
    id: str
    title: str
    type: str
    path: Path
    body: str
    tags: list[str] = field(default_factory=list)
    links: list[Link] = field(default_factory=list)
    status: str = "draft"
    created: str | None = None
    meta: dict = field(default_factory=dict)

    def body_links(self) -> list[str]:
        """Ids of the notes this note links to in its text."""
        return [m.group(1) for m in NOTE_LINK.finditer(self.body)]


@dataclass
class Section:
    """A section of a book in the parts format. A planned section may have no note yet."""
    id: str
    title: str
    number: str = ""
    sources: str = ""
    summary: str = ""
    sv_only: bool = False
    compass: list[str] = field(default_factory=list)
    status: str = "planned"

    @property
    def planned(self) -> bool:
        return self.status == "planned"


@dataclass
class Chapter:
    title: str
    notes: list[str] = field(default_factory=list)
    opening: str = ""
    number: int | None = None
    sources: str = ""
    sv_only: bool = False
    sections: list[Section] = field(default_factory=list)


@dataclass
class Part:
    number: str
    title: str
    chapters: list[Chapter]
    purpose: str = ""


@dataclass
class Source:
    code: str
    reference: str


@dataclass
class Frontmatter:
    series: str
    short_title: str
    subtitle: str
    edition: str
    status: str
    display_date: str
    notice: str


@dataclass
class Volume:
    """A book. The original format lists notes in `chapters`; the parts format holds `parts`, whose
    chapters hold `sections`. `chapters` stays empty in the parts format; use `all_chapters`."""
    name: str
    title: str
    path: Path
    chapters: list[Chapter]
    subtitle: str | None = None
    author: str | None = None
    preface: str = ""
    parts: list[Part] = field(default_factory=list)
    sources: list[Source] = field(default_factory=list)
    reading: str = ""
    languages: bool = False
    frontmatter: Frontmatter | None = None
    cover: str | None = None
    cover_overshoot: float | None = None

    @property
    def all_chapters(self) -> list[Chapter]:
        return self.chapters + [c for p in self.parts for c in p.chapters]

    def sections(self) -> list[Section]:
        return [s for c in self.all_chapters for s in c.sections]


def split_front_matter(text: str, path: Path) -> tuple[dict, str]:
    m = FRONT.match(text)
    if not m:
        raise SourceError(f"{path}: no YAML header between --- lines")
    try:
        meta = yaml.safe_load(m.group(1)) or {}
    except yaml.YAMLError as e:
        raise SourceError(f"{path}: header is not valid YAML: {e}") from None
    if not isinstance(meta, dict):
        raise SourceError(f"{path}: header must be a mapping")
    return meta, m.group(2)


def read_note(path: Path) -> Note:
    meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    links = []
    for raw in meta.get("links") or []:
        if not isinstance(raw, dict) or "to" not in raw:
            raise SourceError(f"{path}: each link needs a 'to' (and a 'rel')")
        links.append(Link(to=str(raw["to"]), rel=str(raw.get("rel", "see-also"))))
    created = meta.get("created")
    return Note(
        id=str(meta.get("id", "")),
        title=str(meta.get("title", "")),
        type=str(meta.get("type", "")),
        path=path,
        body=body,
        tags=[str(t) for t in meta.get("tags") or []],
        links=links,
        status=str(meta.get("status", "draft")),
        created=str(created) if created is not None else None,
        meta=meta,
    )


def note_paths(root: Path) -> list[Path]:
    return sorted((root / "notes").glob("*.qmd"))


def load_notes(root: Path) -> dict[str, Note]:
    """Every note under notes/, by id. Raises on unreadable files; `check` reports the rest."""
    notes: dict[str, Note] = {}
    for path in note_paths(root):
        note = read_note(path)
        if note.id in notes:
            raise SourceError(f"{path}: id '{note.id}' is also used by {notes[note.id].path}")
        notes[note.id] = note
    return notes


def _read_frontmatter(raw: object, path: Path) -> Frontmatter | None:
    if raw is None:
        return None
    if not isinstance(raw, dict):
        raise SourceError(f"{path}: frontmatter must be a mapping")
    fields = ("series", "short_title", "subtitle", "edition", "status", "display_date", "notice")
    missing = [name for name in fields if not raw.get(name)]
    if missing:
        raise SourceError(f"{path}: frontmatter is missing {', '.join(missing)}")
    return Frontmatter(**{name: str(raw[name]) for name in fields})


def read_volume(path: Path) -> Volume:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise SourceError(f"{path}: not valid YAML: {e}") from None
    if not isinstance(data, dict):
        raise SourceError(f"{path}: a volume must be a mapping")
    chapters = [_read_chapter(raw) for raw in data.get("chapters") or []]
    parts = [Part(number=str(raw.get("number", "")), title=str(raw.get("title", "")),
                  chapters=[_read_chapter(c) for c in raw.get("chapters") or []],
                  purpose=" ".join(str(raw.get("purpose") or "").split()))
             for raw in data.get("parts") or []]
    sources = [Source(code=str(raw.get("code", "")), reference=str(raw.get("reference", "")))
               for raw in data.get("sources") or []]
    cover_raw = data.get("cover")
    overshoot_raw = data.get("cover_overshoot")
    return Volume(name=path.stem, title=str(data.get("title", path.stem)), path=path, chapters=chapters,
                  subtitle=data.get("subtitle"), author=data.get("author"),
                  preface=str(data.get("preface") or "").strip(), parts=parts, sources=sources,
                  reading=str(data.get("reading") or "").strip(), languages=bool(data.get("languages")),
                  frontmatter=_read_frontmatter(data.get("frontmatter"), path),
                  cover=str(cover_raw) if cover_raw else None,
                  cover_overshoot=float(overshoot_raw) if overshoot_raw is not None else None)


def _read_chapter(raw: dict) -> Chapter:
    number = raw.get("number")
    return Chapter(title=str(raw.get("title", "")), notes=[str(n) for n in raw.get("notes") or []],
                   opening=str(raw.get("opening") or "").strip(),
                   number=int(number) if number is not None else None,
                   sources=str(raw.get("sources") or ""), sv_only=bool(raw.get("sv_only")),
                   sections=[_read_section(s) for s in raw.get("sections") or []])


def _read_section(raw: dict) -> Section:
    return Section(id=str(raw.get("id", "")), title=str(raw.get("title", "")), number=str(raw.get("number", "")),
                   sources=str(raw.get("sources") or ""), summary=str(raw.get("summary") or ""), sv_only=bool(raw.get("sv_only")),
                   compass=[str(t) for t in raw.get("compass") or []], status=str(raw.get("status", "planned")))


def volume_paths(root: Path) -> list[Path]:
    """Every volume file; shelves.yml lists the shelves of the Books page and is not a volume."""
    return sorted(p for p in (root / "volumes").glob("*.yml") if p.stem != SHELVES)
