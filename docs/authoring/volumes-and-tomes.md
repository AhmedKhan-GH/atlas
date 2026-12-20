# Volumes and Tomes

Volumes under `volumes/<name>.yml` arrange notes and planned sections into ordered books, while `volumes/shelves.yml` groups those books onto shelves for the web home page. Together with figure-only artwork in `latex/covers/figures/` and `web/public/covers/figures/`, these YAML files compose both the web SVG covers and the LuaLaTeX PDF tomes.

## Volume Schemas

`atlas/notes.py` and `web/src/lib/content.ts` accept two volume layouts: the chapter-list format and the `parts` hierarchy format. Top-level keys shared by both formats include `title`, `subtitle`, `author`, `preface`, `sources` (list of `{code, reference}` entries), `reading`, `languages` (boolean flag), and `frontmatter`.

In the chapter-list format, a volume declares a top-level `chapters` list. Each chapter holds `title`, `notes` (a list of note IDs), and optional `opening`, `number`, and `sources` fields:

```yaml
title: Foundations of Machine Learning
subtitle: First Volume
author: Sternbild
preface: |
  Why this volume exists and how to read it.
chapters:
  - title: Learning from data
    opening: |
      A paragraph that leads into the chapter.
    notes: [supervised-learning, loss-function]
```

Each chapter becomes a LaTeX chapter and each note becomes one of its sections anchored at `#sec-<id>`. A single note can appear in multiple volumes, but `atlas check` forbids duplicate note IDs inside the same volume.

In the `parts` hierarchy format, used by all seven current volumes, top-level `parts` hold `number`, `title`, optional `purpose`, and `chapters`. Each chapter holds `number`, `title`, optional `sources`, optional `opening`, optional `sv_only`, and `sections`. Each section defines these fields:

| Section Field | Type | Rule |
|---|---|---|
| `id` | String | Lowercase alphanumeric and hyphens, globally unique across every file in `volumes/`. |
| `title` | String | Non-empty section title shown in syllabi and chapter overviews. |
| `number` | String | Display section number such as `"1.2"`. |
| `sources` | String | Short source codes separated by `" · "` that link to entries in the volume `sources` table. |
| `summary` | String | Concise overview shown under the section title on the site and in tome chapter overviews. |
| `status` | Enum | One of `planned` (default), `draft`, or `written`. Non-planned entries require `notes/<id>.qmd`. |
| `sv_only` | Boolean | Optional flag for SystemVerilog-only sections when the volume sets `languages: true`. |
| `compass` | List of strings | Optional tags rendered beside the section in the syllabus. |
| `concepts` | List of mappings | Optional `{id, role}` concept treatment list consumed by the Next.js concept map. |

```yaml
parts:
  - number: I
    title: Describing hardware
    chapters:
      - number: 1
        title: First designs
        sections:
          - id: hdl-a-first-design
            number: "1.2"
            title: A first design
            sources: CV 1
            status: planned
```

When a volume sets `languages: true` (as `verilog-systemverilog` does), book pages render `V` and `SV` badges on each section. If `sv_only: true` appears on a chapter or section, the page shows `SV` alone. A planned section needs no note file. Once `notes/<id>.qmd` exists, the web book syllabus links the section to `/notes/<id>`. PDF tome builds via `atlas.books.tome_volume()` include only sections whose YAML `status` is not `planned`.

## Shelf Index

`volumes/shelves.yml` defines the shelves on the home page in display order. Each shelf declares a `title` and a `books` list whose items are either a volume stem string or a `{name, description}` mapping.

```yaml
shelves:
  - title: Hardware
    books:
      - name: verilog-systemverilog
        description: Describe and verify digital hardware in Verilog and SystemVerilog.
```

When an entry omits `description`, `default_description()` takes the first two sentences of the volume's `preface`. A volume not listed in `shelves.yml` still renders at `/books/<name>` without a card on `/`. `atlas check` verifies that every `name` in `volumes/shelves.yml` resolves to a `volumes/<name>.yml` file. Four shelves (`Hardware`, `Mathematics`, `Computer science`, and `Machine learning`) currently display all seven volumes.

## Publisher Frontmatter

Every volume that ships with a landing-page cover at `latex/covers/<volume>.pdf` must declare a `frontmatter` mapping with all seven publisher-page fields. `atlas/notes.py` rejects partial `frontmatter` mappings, and `atlas/tome.py` aborts tome assembly if a cover exists without `frontmatter`.

| Field | Generated LaTeX Macro | Role |
|---|---|---|
| `series` | `\AtlasSeries` | Series label on the publisher page (matches shelf domain). |
| `short_title` | `\AtlasShortTitle` | Display short title on the publisher page. |
| `subtitle` | `\AtlasSubtitle` | Subtitle on the publisher page (verified by `tests/test_tome.py` to start with `from `). |
| `edition` | `\AtlasEdition` | Edition label such as `First Edition`. |
| `status` | `\AtlasStatus` | Publication state such as `Draft`. |
| `display_date` | `\AtlasDisplayDate` | Publication month and year such as `November 2026`. |
| `notice` | `\AtlasNotice` | Publication or license notice printed in the colophon block. |

`write_frontmatter_metadata()` also emits `\AtlasFullTitle` from the volume's top-level `title` and escapes LaTeX special characters before it writes `latex/metadata.tex`.

```yaml
title: Interpretability from Circuits to Safety
frontmatter:
  series: Machine learning
  short_title: Interpretability
  subtitle: from Circuits to Safety
  edition: First Edition
  status: Draft
  display_date: November 2026
  notice: Draft for editorial review.
```

## Cover Parity and Opening Sequence

Every volume maintains strict 1:1 figure parity between print and web assets: each vector figure at `latex/covers/figures/<key>.pdf` matches a vector figure at `web/public/covers/figures/<key>.svg`. `test_every_figure_has_matching_web_svg_and_print_pdf()` in `tests/test_tome.py` enforces exact stem equality between both directories.

When `resolve_cover_key()` finds a figure PDF for the volume (`cover:` key or volume stem), `latex/frontmatter.tex` overrides `\maketitle` to emit a uniform three-page opening sequence before the table of contents, preface, and chapters:

1. Full-bleed composed cover over the `#181715` ground with the figure PDF, `IBM Plex Sans Condensed` title and from-line from `frontmatter`, imprint rule, and equal-cap-height hosted `sternbild-wordmark` and `atlas-wordmark`.
2. Lockup page centering the hosted Sternbild logo and wordmark above the hosted Atlas logo and wordmark at equal cap height.
3. Publisher page populated from the macros in `latex/metadata.tex`.

`latex/brand/` and `latex/fonts/` are ignored by Git. During tome assembly, `atlas/assets.py` fetches the hosted SVG marks and `IBMPlexSansCondensed-Regular.ttf` from `STERNBILD_ASSETS_DIR` or `https://sternbild-org.github.io/organization/assets/`, verifies their SHA-256 digests under `_build/brand/`, converts the SVG marks to transparent PDFs, and copies them into the staged `latex/` folder.

Volumes without a matching figure PDF skip `latex/frontmatter.tex` and use Quarto's standard title page instead.
