"""The browsable site: notes, canonical concept pages, books and indexes."""

from __future__ import annotations

from collections import defaultdict
from pathlib import Path

import yaml

from .build import base_config, copy_shared, fresh_dir, write_qmd
from .books import book_page, books_index, read_shelves, shelves_path
from .concepts import Concept, load_concepts
from .notes import TYPES, Note, load_notes, read_volume, volume_paths
from .text import figures_relative_to
from .theme import apply_theme, install_theme

RELATION_NAMES = {
    "depends-on": "Depends on",
    "refines": "Refines",
    "contradicts": "Contradicts",
    "example-of": "Example of",
    "part-of": "Part of",
    "see-also": "See also",
}


def backlinks(notes: dict[str, Note]) -> dict[str, list[tuple[str, str]]]:
    """For each note, (source id, relation) of every note that points at it."""
    back: dict[str, list[tuple[str, str]]] = defaultdict(list)
    for note in notes.values():
        typed = {l.to for l in note.links}
        for link in note.links:
            back[link.to].append((note.id, link.rel))
        for target in set(note.body_links()) - typed:
            back[target].append((note.id, "mentions"))
    return back


def connections(note: Note, notes: dict[str, Note], back: list[tuple[str, str]]) -> str:
    lines = []
    by_rel: dict[str, list[str]] = defaultdict(list)
    for link in note.links:
        by_rel[link.rel].append(link.to)
    for rel, targets in by_rel.items():
        refs = ", ".join(f"[{notes[t].title}]({t}.qmd)" for t in targets if t in notes)
        lines.append(f"- **{RELATION_NAMES.get(rel, rel)}:** {refs}")
    if back:
        refs = ", ".join(f"[{notes[s].title}]({s}.qmd)" for s, _ in sorted(set(back)) if s in notes)
        lines.append(f"- **Linked from:** {refs}")
    if not lines:
        return ""
    return "\n\n## Connections {.unnumbered .atlas-connections}\n\n" + "\n".join(lines) + "\n"


def note_page(note: Note, notes: dict[str, Note], back: list[tuple[str, str]]) -> tuple[dict, str]:
    front = {"title": note.title, "subtitle": note.type.capitalize(), "categories": note.tags}
    if note.created:
        front["date"] = note.created
    front["atlas"] = {"id": note.id, "status": note.status}
    body = figures_relative_to(note.body, "../") + connections(note, notes, back)
    return front, body


def concept_page(concept: Concept) -> tuple[dict, str]:
    front = {"title": concept.title, "subtitle": "Canonical Concept", "description": concept.summary}
    return front, figures_relative_to(concept.body, "../")


def mermaid_map(notes: dict[str, Note]) -> str:
    """The typed links as a flowchart; mermaid ids can't hold hyphens, so nodes are numbered."""
    key = {nid: f"n{i}" for i, nid in enumerate(sorted(notes))}
    lines = ["flowchart LR"]
    for nid in sorted(notes):
        title = notes[nid].title.replace('"', "'")
        lines.append(f'  {key[nid]}["{title}"]')
    for note in notes.values():
        for link in note.links:
            if link.to in key:
                lines.append(f"  {key[note.id]} -->|{link.rel}| {key[link.to]}")
    for nid in sorted(notes):
        lines.append(f'  click {key[nid]} "notes/{nid}.html"')
    return "```{mermaid}\n" + "\n".join(lines) + "\n```\n"


def assemble(root: Path) -> Path:
    notes = load_notes(root)
    concepts = load_concepts(root)
    dest = fresh_dir(root / "_build" / "site")
    copy_shared(root, dest)
    install_theme(root, dest)
    config = apply_theme(base_config(root, "site"))
    volumes = [read_volume(p) for p in volume_paths(root)]
    if not notes:
        # With no notes the home page is the shelf; the notes listing moves to its own page.
        navbar = config["website"]["navbar"]
        navbar["left"] = [{"href": "index.qmd", "text": "Books"}, {"href": "notes.qmd", "text": "Notes"},
                          {"href": "concepts/index.qmd", "text": "Concepts"},
                          {"href": "browse/types.qmd", "text": "By type"}, {"href": "browse/map.qmd", "text": "Map"}]
    (dest / "_quarto.yml").write_text(yaml.safe_dump(config, sort_keys=False), encoding="utf-8")

    back = backlinks(notes)
    for note in notes.values():
        front, body = note_page(note, notes, back.get(note.id, []))
        write_qmd(dest / "notes" / f"{note.id}.qmd", front, body)

    for concept in concepts.values():
        front, body = concept_page(concept)
        write_qmd(dest / "concepts" / f"{concept.id}.qmd", front, body)
    concept_list = "\n".join(
        f"- [{concept.title}]({concept.id}.qmd): {concept.summary}"
        for concept in sorted(concepts.values(), key=lambda item: item.title.lower())
    )
    write_qmd(dest / "concepts" / "index.qmd", {"title": "Concepts"},
              "Canonical definitions and explanations. Books link to these pages instead of reintroducing concepts.\n\n"
              + (concept_list or "No concepts yet."))

    write_qmd(dest / ("index.qmd" if notes else "notes.qmd"), {
        "title": "Atlas" if notes else "Notes",
        **({"subtitle": f"{len(notes)} notes"} if notes else {}),
        **({"listing": {
            "contents": "notes/*.qmd",
            "type": "table",
            "fields": ["title", "subtitle", "categories", "date"],
            "field-display-names": {"subtitle": "Type"},
            "categories": True,
            "sort-ui": True,
            "filter-ui": True,
            "sort": "title",
        }} if notes else {}),
    }, ("Every note in Atlas. Filter by tag on the right, or search from the top bar. "
        "The [books](books/index.qmd) arrange these notes into chapters, in the order you read them." if notes
        else "No notes yet. Add one to `notes/`; see the README for the format."))

    shelves = read_shelves(shelves_path(root))
    if not notes:
        front, body = books_index(volumes, shelves, notes, prefix="books/", css="books.css")
        front["title"] = "Atlas"
        intro = ("::: {.home-intro}\nAtlas is Sternbild's knowledge base. It holds notes on single ideas and "
                 "the books that put them in order.\n:::\n\n")
        write_qmd(dest / "index.qmd", front, intro + body)
    for volume in volumes:
        front, body = book_page(volume, notes)
        write_qmd(dest / "books" / f"{volume.name}.qmd", front, body)
    front, body = books_index(volumes, shelves, notes)
    write_qmd(dest / "books" / "index.qmd", front, body)

    sections = []
    for kind in TYPES:
        members = sorted((n for n in notes.values() if n.type == kind), key=lambda n: n.title.lower())
        if members:
            sections.append(f"## {kind.capitalize()}s\n\n" + "\n".join(f"- [{n.title}](../notes/{n.id}.qmd)" for n in members))
    write_qmd(dest / "browse" / "types.qmd", {"title": "By type"}, "\n\n".join(sections) or "No notes yet.")

    map_body = ("How the notes build on each other. Click a box to open it.\n\n" + mermaid_map(notes)) if notes else "No notes yet."
    write_qmd(dest / "browse" / "map.qmd", {"title": "Map", "page-layout": "full"}, map_body)
    return dest
