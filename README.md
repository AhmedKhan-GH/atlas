# Atlas

Sternbild's knowledge base. Knowledge is written once as notes and canonical concept pages in Quarto Markdown, one idea per file. From those sources Atlas builds two things:

- a **site** to browse them by tag, by type, on a map of their links, or by full-text search;
- **tomes**: volumes that put chosen notes in a reading order and render them to PDF through LaTeX.

## Layout

```
notes/           one .qmd file per idea, named after its id
concepts/        canonical concept pages, their template and shared notation
volumes/         one .yml file per tome: chapters and the notes in each
figures/         scripts that draw figures into figures/out (SVG for the site, PDF for the tomes)
references.bib   the bibliography every note cites from
latex/           the tome style, fonts, vector covers and the Sternbild–Atlas lockup
quarto/          Quarto settings for the tomes (and the old Quarto site)
atlas/           the Python package that checks the sources and builds the tomes
web/             the site: a Next.js app that reads volumes/ and notes/ directly
_build/          everything generated (ignored by git)
```

Every section is written to the house style in [STYLE.md](STYLE.md), and [PROCESS.md](PROCESS.md) describes how sections are planned, drafted, checked and revised.

## A note

```markdown
---
id: gradient-descent
title: Gradient descent
type: method
tags: [optimization, training]
links:
  - to: loss-function
    rel: depends-on
status: draft
created: 2026-11-08
---

Gradient descent lowers a [loss function](loss-function.qmd) by stepping against its gradient,
$\theta \leftarrow \theta - \eta \nabla L(\theta)$ [@ruder2016overview].

![The path of gradient descent on a bowl-shaped loss.](/figures/out/gradient-descent-path)

## Choosing the step size

Subsections use `##`; the note's title is its first heading.
```

- **id**: lowercase letters, digits and hyphens. The file is `notes/<id>.qmd`. An id never changes once other notes link to it.
- **type**: one of `concept`, `method`, `result`, `person`, `project`, `decision`, `source`.
- **links**: typed connections, each with `to` (an id) and `rel`: `depends-on`, `refines`, `contradicts`, `example-of`, `part-of` or `see-also`.
- **In the text**, link another note with a plain relative link: `[loss function](loss-function.qmd)`. It works in any Markdown editor, on the site and, as a cross-reference, in the tome.
- **Math** is LaTeX: `$...$` inline, `$$...$$` displayed.
- **Citations** are `[@key]` with the key in `references.bib`.
- **Figures** are `![Caption](/figures/out/<name>)` with no extension.

## A Concept Page

A canonical concept lives at `concepts/<id>.qmd`. Its front matter declares `id`, `title`, `summary`, `depends_on`, `related`, `broader` and `root`. Use an empty list for no `depends_on` or `related` targets, and a blank value for no `broader` target.

```yaml
---
id: function
title: Function
summary: A rule that assigns exactly one output in a codomain to each input in a domain.
depends_on: [set]
related: []
broader:
root: false
---
```

`depends_on` links are definitional and form an acyclic graph to a root. `related` links are illustrative and never count as prerequisites. A root has `root: true` and no prerequisites.

Copy `concepts/TEMPLATE.md` for the required sections and follow `concepts/NOTATION.md`. [CONCEPTS.md](CONCEPTS.md) describes the registry and the section treatment roles.

## A volume

```yaml
title: Foundations of Machine Learning
subtitle: A first volume of Atlas
author: Sternbild
preface: |
  Why this volume exists and how to read it.
chapters:
  - title: Learning from data
    opening: |
      A paragraph that leads into the chapter.
    notes: [supervised-learning, loss-function]
```

Each chapter becomes a LaTeX chapter, and each note one of its sections, anchored at its id. A link between two notes in the same volume becomes a cross-reference. "Depends on" links are printed under the section title. One note can appear in many volumes but only once per volume.

A book can also be arranged in parts, with sections that have no note yet:

```yaml
parts:
  - number: I
    title: Describing hardware
    chapters:
      - number: 1
        title: First designs
        sections:
          - {id: hdl-a-first-design, number: "1.2", title: A first design, sources: CV 1, status: planned}
```

A planned section needs no note. Once its note exists, the section links to it on the Books pages of the site. Tomes print only the sections that have notes. A section can also declare `summary`, which supplies its overview on the site and in the tome. The tome places a linked chapter overview with these summaries before the first section.

## Book Front Matter

Every covered tome uses the same opening sequence: the landing-page vector cover, the Sternbild–Atlas lockup, the publisher page, the contents, the preface, and the chapters. The shared template in `latex/frontmatter.tex` defines all three opening pages. The builder in `atlas/tome.py` supplies their values through generated LaTeX macros, so a new book needs no template edit.

A volume declares its publisher-page fields under `frontmatter`:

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

All seven fields are required when `latex/covers/<volume>.pdf` exists. The `notice` field holds the publication or license statement. The volume's top-level `title` supplies the full title on the publisher page. A volume without a landing-page cover keeps a plain title page instead.

## Commands

```sh
uv sync
uv run atlas check            # source links, note fields, concept graph and file names
uv run atlas figures          # run figures/*.py
uv run atlas site             # _build/site/_site/index.html
uv run atlas site --preview   # serve the site and rebuild on change
uv run atlas tome foundations # _build/foundations.pdf
uv run atlas build            # all of the above
uv run pytest
```

The site is a Next.js app in `web/`, styled like Compass. It reads `volumes/`, `notes/` and `concepts/` on every request,
so an edit shows when you refresh the page; nothing needs rebuilding.

```sh
cd web
npm install
npm run dev     # http://127.0.0.1:4410
npm run check   # types and tests
npm run build   # a production build; npm start serves it on the same port
```

Building the tomes needs [Quarto](https://quarto.org) and a TeX distribution with LuaLaTeX (MacTeX or TinyTeX). `atlas build` stops if `check` finds a problem.

### Documentation

```sh
uv run --no-project --python 3.12 \
  --with "git+https://github.com/AhmedKhan-GH/organization@docs-v2.3.4#subdirectory=packages/sternbild-docs" \
  sternbild-docs check-headings

uv run --no-project --python 3.12 \
  --with mkdocs==1.6.1 \
  --with mkdocs-material==9.8.1 \
  --with mkdocs-awesome-nav==3.3.0 \
  --with pymdown-extensions==13.1 \
  --with "git+https://github.com/AhmedKhan-GH/organization@docs-v2.3.4#subdirectory=packages/sternbild-docs" \
  mkdocs build --strict -d build/docs-site
```
