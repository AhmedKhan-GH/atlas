"""Canonical concept pages: one Quarto Markdown file per concept."""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path

from .notes import SourceError, split_front_matter

CONCEPT_FIELDS = ("id", "title", "summary", "depends_on", "related", "broader", "root")
CONCEPT_RELATIONS = ("depends_on", "related", "broader")


@dataclass
class Concept:
    id: str
    title: str
    summary: str
    path: Path
    body: str
    depends_on: list[str] = field(default_factory=list)
    related: list[str] = field(default_factory=list)
    broader: str | None = None
    root: bool = False
    meta: dict = field(default_factory=dict)


def _targets(raw: object, name: str, path: Path) -> list[str]:
    if raw is None:
        return []
    if not isinstance(raw, list):
        raise SourceError(f"{path}: {name} must be a list")
    return [str(target) for target in raw]


def read_concept(path: Path) -> Concept:
    meta, body = split_front_matter(path.read_text(encoding="utf-8"), path)
    root = meta.get("root", False)
    if not isinstance(root, bool):
        raise SourceError(f"{path}: root must be true or false")
    broader = meta.get("broader")
    if broader is not None and not isinstance(broader, str):
        raise SourceError(f"{path}: broader must be a concept id or empty")
    return Concept(
        id=str(meta.get("id", "")),
        title=str(meta.get("title", "")),
        summary=str(meta.get("summary", "")),
        path=path,
        body=body,
        depends_on=_targets(meta.get("depends_on"), "depends_on", path),
        related=_targets(meta.get("related"), "related", path),
        broader=broader,
        root=root,
        meta=meta,
    )


def concept_paths(root: Path) -> list[Path]:
    return sorted((root / "concepts").glob("*.qmd"))


def load_concepts(root: Path) -> dict[str, Concept]:
    concepts: dict[str, Concept] = {}
    for path in concept_paths(root):
        concept = read_concept(path)
        if concept.id in concepts:
            raise SourceError(f"{path}: id '{concept.id}' is also used by {concepts[concept.id].path}")
        concepts[concept.id] = concept
    return concepts
