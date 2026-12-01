---
kind: index
---

# Authoring

Authoring in Atlas centers on plain-text Quarto Markdown and YAML files under `concepts/`, `notes/`, `volumes/`, `figures/`, and `references.bib`. Every source file follows explicit schemas that `atlas check` verifies before publication.

```mermaid
flowchart LR
    concepts["concepts/<id>.qmd"] -->|defines terms| notes["notes/<id>.qmd"]
    notes -->|ordered in| volumes["volumes/<name>.yml"]
    volumes -->|grouped by| shelves["volumes/shelves.yml"]
    figures["figures/*.py"] -->|embeds in| notes
    figures -->|embeds in| concepts
    bib["references.bib"] -->|cited by| notes
    bib -->|cited by| concepts
```

Relationships between canonical concepts, atomic notes, volume outlines, figures, and bibliography entries.

## Source Artifacts

Canonical concept pages in `concepts/<id>.qmd` establish one formal definition and one notation standard for each foundational idea. Concepts link to prerequisites through `depends_on` to form an acyclic graph rooted at primitive notions such as `set`. Currently 16 canonical concepts live in `concepts/`.

Atomic notes in `notes/<id>.qmd` express one focused topic per file with Quarto Markdown, LaTeX math, numbered blocks, and typed note-to-note links. Currently 18 atomic notes exist in `notes/`. Volumes in `volumes/<name>.yml` arrange notes and planned sections into parts and chapters, and `volumes/shelves.yml` groups the seven volumes into four shelves.

## Figures and Bibliography

Every diagram comes from a Python Matplotlib script under `figures/*.py`. Each script calls `atlas.figures.save(fig, name)` to write paired `.svg` and `.pdf` outputs into `figures/out/`. Notes and concepts embed figures without extensions so web renderers pick SVG and LuaLaTeX picks PDF.

Shared academic references live in `references.bib` at the repository root, which currently holds 31 BibTeX entries. Both the Next.js web application and the Quarto pipelines resolve `[@key]` citations from this single file. Volume YAML files also maintain per-book `sources` tables with short reference codes.

## Authoring Guides

The table directs contributors to the detailed schema and style reference for each authoring area.

| Guide | Scope |
|---|---|
| [Concept Graph](concept-graph.md) | Canonical concept frontmatter, DAG rules, seven required sections, shared notation, and treatment roles. |
| [Notes and Style](notes-and-style.md) | Note frontmatter, Quarto blocks, section and chapter numbering, editorial style, and citation rules. |
| [Volumes and Tomes](volumes-and-tomes.md) | Chapter-list and `parts` volume schemas, `shelves.yml`, publisher frontmatter, and cover parity. |
