"""The rules every build enforces: stable ids, known types, and no broken links."""

from __future__ import annotations

from pathlib import Path

from .books import read_shelves, shelves_path
from .concepts import CONCEPT_FIELDS, Concept, concept_paths, read_concept
from .notes import ID, RELATIONS, SECTION_STATUSES, TYPES, Section, SourceError, note_paths, read_note, read_volume, volume_paths


def check(root: Path) -> list[str]:
    """Every problem in the sources, as 'file: message'. An empty list means the sources are sound."""
    problems = check_concepts(root)
    notes = {}
    for path in note_paths(root):
        try:
            note = read_note(path)
        except SourceError as e:
            problems.append(str(e))
            continue
        where = path.relative_to(root)
        if not ID.match(note.id):
            problems.append(f"{where}: id '{note.id}' must be lowercase letters, digits and hyphens")
        elif path.stem != note.id:
            problems.append(f"{where}: the file must be named after its id ({note.id}.qmd)")
        if note.id in notes:
            problems.append(f"{where}: id '{note.id}' is also used by {notes[note.id].path.relative_to(root)}")
        if not note.title:
            problems.append(f"{where}: missing title")
        if note.type not in TYPES:
            problems.append(f"{where}: type '{note.type}' is not one of {', '.join(TYPES)}")
        for link in note.links:
            if link.rel not in RELATIONS:
                problems.append(f"{where}: link to '{link.to}' has relation '{link.rel}', not one of {', '.join(RELATIONS)}")
        notes.setdefault(note.id, note)

    for note in notes.values():
        where = note.path.relative_to(root)
        for target in [l.to for l in note.links] + note.body_links():
            if target not in notes:
                problems.append(f"{where}: links to '{target}', which no note has as its id")

    section_ids: dict[str, Path] = {}
    for path in volume_paths(root):
        where = path.relative_to(root)
        try:
            volume = read_volume(path)
        except SourceError as e:
            problems.append(str(e))
            continue
        if not volume.all_chapters:
            problems.append(f"{where}: has no chapters")
        seen: set[str] = set()
        for chapter in volume.all_chapters:
            if not chapter.title:
                problems.append(f"{where}: a chapter has no title")
            for nid in chapter.notes:
                if nid not in notes:
                    problems.append(f"{where}: chapter '{chapter.title}' lists '{nid}', which no note has as its id")
                if nid in seen:
                    problems.append(f"{where}: '{nid}' appears twice in the volume")
                seen.add(nid)
            for section in chapter.sections:
                problems.extend(check_section(where, chapter.title, section, notes, section_ids))

    try:
        shelves = read_shelves(shelves_path(root))
    except SourceError as e:
        problems.append(str(e))
        shelves = []
    names = {p.stem for p in volume_paths(root)}
    for shelf in shelves:
        for book in shelf.books:
            if book.name not in names:
                problems.append(f"volumes/shelves.yml: shelf '{shelf.title}' lists '{book.name}', which is not a volume")
    return problems


def check_concepts(root: Path) -> list[str]:
    """Concept metadata is complete, and definitional dependencies form a rooted acyclic graph."""
    problems: list[str] = []
    concepts: dict[str, Concept] = {}
    for path in concept_paths(root):
        where = path.relative_to(root)
        try:
            concept = read_concept(path)
        except SourceError as e:
            problems.append(str(e))
            continue
        for name in CONCEPT_FIELDS:
            if name not in concept.meta:
                problems.append(f"{where}: missing {name}")
        if not ID.match(concept.id):
            problems.append(f"{where}: id '{concept.id}' must be lowercase letters, digits and hyphens")
        elif path.stem != concept.id:
            problems.append(f"{where}: the file must be named after its id ({concept.id}.qmd)")
        if concept.id in concepts:
            problems.append(f"{where}: id '{concept.id}' is also used by {concepts[concept.id].path.relative_to(root)}")
        if not concept.title:
            problems.append(f"{where}: missing title")
        if not concept.summary:
            problems.append(f"{where}: missing summary")
        concepts.setdefault(concept.id, concept)

    for concept in concepts.values():
        where = concept.path.relative_to(root)
        for name in ("depends_on", "related"):
            for target in getattr(concept, name):
                if target not in concepts:
                    problems.append(f"{where}: {name} target '{target}' has no concept page")
        if concept.broader and concept.broader not in concepts:
            problems.append(f"{where}: broader target '{concept.broader}' has no concept page")
        if concept.root and concept.depends_on:
            problems.append(f"{where}: roots have no depends_on entries")

    state: dict[str, int] = {}
    stack: list[str] = []

    def visit(nid: str) -> None:
        state[nid] = 1
        stack.append(nid)
        for target in concepts[nid].depends_on:
            if target not in concepts:
                continue
            if state.get(target) == 1:
                cycle = stack[stack.index(target):] + [target]
                where = concepts[nid].path.relative_to(root)
                problems.append(f"{where}: depends_on cycle: {' -> '.join(cycle)}")
            elif target not in state:
                visit(target)
        stack.pop()
        state[nid] = 2

    for nid in concepts:
        if nid not in state:
            visit(nid)

    def reaches_root(nid: str, seen: set[str]) -> bool:
        concept = concepts[nid]
        if concept.root:
            return True
        if nid in seen:
            return False
        return any(reaches_root(target, seen | {nid}) for target in concept.depends_on if target in concepts)

    for nid in concepts:
        if not reaches_root(nid, set()):
            where = concepts[nid].path.relative_to(root)
            problems.append(f"{where}: no root is reachable through depends_on")
    return problems


def check_section(where: Path, chapter: str, section: Section, notes: dict, section_ids: dict[str, Path]) -> list[str]:
    """A section needs a valid id used by no other section in Atlas, and a note unless it is planned."""
    out = []
    if not ID.match(section.id):
        return [f"{where}: section id '{section.id}' in chapter '{chapter}' must be lowercase letters, digits and hyphens"]
    if not section.title:
        out.append(f"{where}: section '{section.id}' has no title")
    if section.id in section_ids:
        out.append(f"{where}: section id '{section.id}' is also used in {section_ids[section.id]}")
    section_ids.setdefault(section.id, where)
    if section.status not in SECTION_STATUSES:
        out.append(f"{where}: section '{section.id}' has status '{section.status}', not one of {', '.join(SECTION_STATUSES)}")
    elif not section.planned and section.id not in notes:
        out.append(f"{where}: section '{section.id}' is not planned but no note has that id")
    return out
