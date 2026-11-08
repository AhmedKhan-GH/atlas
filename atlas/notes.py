"""Reading the sources: notes (one .qmd per idea) and volumes (a tome's reading order)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path

import yaml

TYPES = ("concept", "method", "result", "person", "project", "decision", "source")
RELATIONS = ("depends-on", "refines", "contradicts", "example-of", "part-of", "see-also")
ID = re.compile(r"^[a-z0-9][a-z0-9-]*$")
FRONT = re.compile(r"\A---\n(.*?)\n---[ \t]*\n?(.*)\Z", re.S)
# A link to another note is a plain relative link to its file: [text](note-id.qmd) or (note-id.qmd#part).
NOTE_LINK = re.compile(r"\]\(([a-z0-9][a-z0-9-]*)\.qmd(#[^)\s]*)?\)")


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
class Chapter:
    title: str
    notes: list[str]
    opening: str = ""


@dataclass
class Volume:
    name: str
    title: str
    path: Path
    chapters: list[Chapter]
    subtitle: str | None = None
    author: str | None = None
    preface: str = ""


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


def read_volume(path: Path) -> Volume:
    try:
        data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise SourceError(f"{path}: not valid YAML: {e}") from None
    chapters = []
    for raw in data.get("chapters") or []:
        chapters.append(Chapter(title=str(raw.get("title", "")), notes=[str(n) for n in raw.get("notes") or []],
                                opening=str(raw.get("opening") or "").strip()))
    return Volume(name=path.stem, title=str(data.get("title", path.stem)), path=path, chapters=chapters,
                  subtitle=data.get("subtitle"), author=data.get("author"),
                  preface=str(data.get("preface") or "").strip())


def volume_paths(root: Path) -> list[Path]:
    return sorted((root / "volumes").glob("*.yml"))
