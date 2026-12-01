---
kind: index
---

# Architecture

Atlas uses a single-source design at the repository root. Plain-text Quarto Markdown and YAML files drive validation, figure scripts, web views, and LuaLaTeX PDF tomes.

```mermaid
flowchart TB
    subgraph Sources["Canonical Content and Metadata"]
        concepts["concepts/*.qmd"]
        notes["notes/*.qmd"]
        volumes["volumes/*.yml and shelves.yml"]
        bib["references.bib"]
        figsrc["figures/*.py"]
    end

    figsrc -->|"atlas figures"| figout["figures/out/*.svg and *.pdf"]
    concepts & notes & volumes -->|"atlas check"| validator["atlas/check.py"]

    subgraph PrintPipeline["PDF Tome Pipeline"]
        tome["atlas/tome.py and atlas/text.py"]
        tex["latex/preamble.tex, frontmatter.tex, covers"]
        qbook["Quarto Book (_build/tome/)"]
        pdf["_build/<volume>.pdf"]
        tome --> qbook
        tex --> qbook
        figout -->|".pdf"| qbook
        bib --> qbook
        qbook -->|"quarto render --to pdf"| pdf
    end

    subgraph WebPaths["Web Publishing Paths"]
        reader["web/src/lib/content.ts"]
        md["web/src/lib/markdown.ts"]
        cmap["web/src/lib/concept-map.ts"]
        nextapp["Next.js Web App (127.0.0.1:4410)"]
        qsite["atlas/site.py (_build/site/)"]
        reader --> md & cmap
        md & cmap --> nextapp
        figout -->|".svg"| nextapp
        bib -->|"web/src/lib/bibliography.ts"| md
        figout -->|".svg"| qsite
        bib --> qsite
    end

    concepts & notes & volumes --> tome
    concepts & notes & volumes --> reader
    concepts & notes & volumes --> qsite
```

Data flow from repository sources through Python validation and build modules and the Next.js web application.

## Repository Layout

The repository keeps source content at the top level and isolates generated build artifacts under `_build/` and `figures/out/`. The table summarizes each active product path in the workspace.

| Path | Role |
|---|---|
| `concepts/` | Canonical concept pages (`*.qmd`), `TEMPLATE.md`, and `NOTATION.md`. |
| `notes/` | Atomic Quarto Markdown notes (`<id>.qmd`), one idea per file. |
| `volumes/` | Volume outlines (`*.yml`) and the shelf index (`shelves.yml`). |
| `figures/` | Matplotlib scripts (`*.py`) and generated SVG and PDF files in `figures/out/`. |
| `references.bib` | Shared BibTeX bibliography for web pages, static Quarto HTML, and PDF tomes. |
| `site/` | Static product landing page deployed to GitHub Pages. |
| `atlas/` | Python package (`atlas` CLI) for validation, figure execution, static site assembly, and PDF tomes. |
| `web/` | Next.js web application (`@atlas/web`) that reads repository sources per request. |
| `quarto/` | Base Quarto settings (`site.yml`, `tome.yml`), stylesheets, and local light and dark theme assets. |
| `latex/` | Tome preamble, opening-page template, lockup PDFs, and vector PDF covers. |
| `tests/` | Python `pytest` test suite (46 tests across 5 files). |
| `_build/` | Gitignored directory for cached LaTeX fonts, assembled Quarto sites, tome projects, and compiled PDFs. |

## `atlas/` Python Modules

The `atlas` package declares a single CLI entry point (`atlas = "atlas.cli:main"`) in `pyproject.toml` and splits validation, content models, figure generation, font fetching, and Quarto assembly across 13 modules. [Publishing Pipeline](publishing-pipeline.md) describes how these modules execute in sequence.

| Module | Responsibility |
|---|---|
| `atlas/__init__.py` | Package docstring. |
| `atlas/cli.py` | CLI parser (`check`, `figures`, `site`, `tome`, `build`) and workspace root lookup. |
| `atlas/notes.py` | Dataclasses (`Link`, `Note`, `Section`, `Chapter`, `Part`, `Source`, `Frontmatter`, `Volume`), controlled vocabularies, YAML frontmatter parser, and note or volume readers. |
| `atlas/concepts.py` | `Concept` dataclass, `CONCEPT_FIELDS`, `CONCEPT_RELATIONS`, and canonical concept readers. |
| `atlas/books.py` | Shelf reader (`read_shelves`), progress and size helpers, Quarto book page builders, and `tome_volume()` filtering. |
| `atlas/check.py` | Source validator (`check`, `check_concepts`, `check_section`) for IDs, links, shelves, and the concept dependency graph. |
| `atlas/text.py` | Quarto Markdown transforms for tomes: equation labels, contents page-break guards, vocabulary tables, figure paths, cross-references, and heading shifts. |
| `atlas/figures.py` | Dual-format `save(fig, name)` helper and `render_all(root)` runner with headless `MPLBACKEND=Agg`. |
| `atlas/fonts.py` | Build-time LaTeX font fetcher with SHA-256 verification and `_build/fonts/` caching. |
| `atlas/build.py` | Shared Quarto assembly helpers: `_build/`-guarded `fresh_dir`, shared asset copies, config loader, and Quarto invocation. |
| `atlas/theme.py` | Sternbild `1.0.0` URL theme configuration and local Quarto theme installation. |
| `atlas/site.py` | Static Quarto website assembler for notes, backlinks, concepts, books, type lists, and a Mermaid note map. |
| `atlas/tome.py` | Quarto book assembler for preface, chapter files, chapter overviews, bibliography, cover copies, font staging, and LaTeX metadata macros. |

## Dual-Engine Parity

Atlas parses the same plain-text source files in two runtimes. Python modules in `atlas/notes.py`, `atlas/concepts.py`, `atlas/books.py`, and `atlas/text.py` validate sources and assemble print tomes. TypeScript modules in `web/src/lib/content.ts`, `web/src/lib/books.ts`, and `web/src/lib/markdown.ts` implement the exact same file layouts, controlled vocabularies, block counters, and cross-reference rules for the live web application.

Every Next.js App Router page exports `dynamic = "force-dynamic"` and calls `readAtlas()`, `findVolume()`, or `loadNotes()` per request. `atlasRoot()` and `bibliography()` mark dynamic filesystem paths with `/*turbopackIgnore: true*/`, so Next.js reads repository files at runtime instead of static bundle time. Automated tests in `web/test/content.test.ts` confirm that the TypeScript loader reads live repository volumes cleanly.

One narrow boundary differs between the two runtimes today. `web/src/lib/content.ts` and `web/src/lib/concept-map.ts` parse section-level `concepts:` treatment declarations from `volumes/*.yml` and graph them on `/concepts/map`. `atlas/notes.py` and `atlas/check.py` do not yet parse or validate `concepts:` entries on volume sections.
