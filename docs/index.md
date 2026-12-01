---
kind: index
---

# Introduction

Atlas is Sternbild's knowledge base. Authors write content once as Quarto Markdown files and YAML outlines at the repository root. From this single source, Atlas builds a live Next.js web application, a static Quarto HTML site, and LuaLaTeX PDF tomes.

```mermaid
flowchart LR
    sources["Quarto Markdown and YAML"] -->|atlas check| valid["Validated Sources"]
    figures["figures/*.py"] -->|SVG and PDF| valid
    valid -->|per request| web["Next.js Web App"]
    valid -->|atlas site| qsite["Quarto HTML Site"]
    valid -->|atlas tome| tome["LuaLaTeX PDF Tomes"]
```

Single-source flow from plain-text repository files to web interfaces and print tomes.

## Canonical Concepts and Volume Paths

Atlas separates formal definitions from pedagogical order. Canonical concept pages in `concepts/` state what an idea is with one formal definition and shared notation. Each concept declares definitional prerequisites in an acyclic graph that reaches a root concept.

Volumes in `volumes/` and atomic notes in `notes/` arrange ideas into linear reading paths. Book sections motivate, apply, or extend a concept, and they link to the canonical page. As a result, books avoid duplicate formal definitions across volumes, and one note can appear in multiple books.

## Shelves and Volumes

The repository holds 16 canonical concepts with `set` as the root, 18 atomic notes, 37 dual-format figures from 13 scripts, and 31 entries in `references.bib`. Four shelves in `volumes/shelves.yml` organize seven volumes across 2,472 total sections. The table lists every shelf and volume in the repository.

| Shelf | Volume | Title | Parts | Chapters | Sections | Written Notes | Sources |
|---|---|---|---:|---:|---:|---:|---:|
| Hardware | `verilog-systemverilog` | RTL Design from Gates to Systems | 12 | 55 | 316 | 0 | 19 |
| Hardware | `chip-design` | VLSI Design from Transistors to Tapeout | 12 | 61 | 348 | 0 | 9 |
| Mathematics | `arithmetic-to-tensors` | Algebra from Arithmetic to Tensors | 11 | 59 | 289 | 3 | 15 |
| Mathematics | `probability-and-statistics` | Probability from Sampling to Inference | 13 | 61 | 343 | 0 | 10 |
| Mathematics | `set-theory` | Set Theory from Proofs to Incompleteness | 19 | 90 | 412 | 0 | 24 |
| Computer science | `algorithms` | Algorithms from Euclid to Satisfiability | 18 | 80 | 373 | 0 | 13 |
| Machine learning | `interpretability-and-alignment` | Interpretability from Circuits to Safety | 17 | 72 | 391 | 15 | 404 |

All seven volumes declare publisher frontmatter and pair each vector PDF cover with a PNG cover. Fifteen sections in `interpretability-and-alignment` hold draft notes, while `arithmetic-to-tensors` links three notes in `notes/` whose YAML entries keep `planned` status.

## Documentation Map

The table maps each area of the Atlas documentation.

| Section | Scope |
|---|---|
| [Architecture](architecture/index.md) | Repository layout, `atlas/` Python modules, dual-engine parity, and [Publishing Pipeline](architecture/publishing-pipeline.md). |
| [Authoring](authoring/index.md) | [Concept Graph](authoring/concept-graph.md), [Notes and Style](authoring/notes-and-style.md), and [Volumes and Tomes](authoring/volumes-and-tomes.md). |
| [Web Interface](web/index.md) | Per-request disk reads, Sternbild themes, asset checks, and [Routes and Concept Map](web/routes-and-concept-map.md). |
| [Development](development/index.md) | Toolchain prerequisites, validation, unit tests, and [Development Basics](development/development-basics.md). |
