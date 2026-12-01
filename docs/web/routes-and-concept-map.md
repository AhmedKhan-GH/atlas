# Routes and Concept Map

The Next.js application in `web/` exposes ten dynamic routes over the repository files. It pairs a `unified` Markdown and KaTeX renderer with bibliography and cross-reference lookups. It also groups large source bibliographies alphabetically and draws an interactive `d3-force` concept map.

## App Router Routes

Every route under `web/src/app/` reads directly from disk on each request. The table lists all routes and their rendered views.

| Route | View |
|---|---|
| `/` | Shelves index from `volumes/shelves.yml` with PNG covers (`/covers/<name>.png`), descriptions, chapter and section counts, and written-section progress bars. |
| `/books/[name]` | Volume syllabus with cover, preface, source table, parts, chapters, lessons, `V`/`SV` badges when `languages: true`, `planned` labels, and sticky `OnThisPage` rail. |
| `/notes` | Alphabetical table of all notes with title, `type`, `tags`, and `created` date. |
| `/notes/[id]` | Rendered note with book and section breadcrumb, metadata, section summary, KaTeX body, outgoing and incoming `Connections`, and `OnThisPage` outline. |
| `/concepts` | Alphabetical table of canonical concepts with one-line summaries and a link to `/concepts/map`. |
| `/concepts/[id]` | Rendered canonical concept page with `Root` badge when `root: true` and `OnThisPage` outline. |
| `/concepts/map` | Interactive `d3-force` SVG graph (`ConceptMap`) of canonical concepts, concept links, and book-section treatments. |
| `/browse/types` | Notes grouped under headings for each populated value in `TYPES`. |
| `/browse/map` | Table of typed frontmatter links between notes with source, relation label, and target. |
| `/figures/out/[name]` | Route handler that serves `<name>.svg` (or a matched `.svg`, `.png`, `.jpg`, `.jpeg`, or `.pdf` file) from `figures/out/` with `Cache-Control: no-store`. |

## Markdown and Math Pipeline

`web/src/lib/markdown.ts` converts Quarto Markdown into HTML with the same numbering rules as `atlas/text.py` and `latex/preamble.tex`. First, `prepare()` normalizes Pandoc syntax outside fenced code blocks. It isolates fenced div delimiters (`::: {#def-...}`), moves equation labels (`{#eq-...}`) onto separate lines after `$$`, and marks lettered exercise lists (`(a)`, `a.`, `a)`).

Next, `unified` runs `remark-parse`, `remark-gfm`, `remark-math`, the custom `atlas` remark transform, `remark-rehype`, `rehype-katex`, and `rehype-stringify`. The `atlas` transform performs four passes:

- Numbers fenced blocks (`#def-`, `#thm-`, `#lem-`, `#cor-`, `#prp-`, `#cnj-`, `#exm-`, `#exr-`, `#sol-`, `#rem-`) per section (`1.2.1`). It also formats unnumbered `.proof`, `.remark`, and `.solution` blocks with a filled square (`∎`) on proofs.
- Numbers display equations, `#fig-` figures, and `#tbl-` tables per chapter after `web/src/lib/notes.ts` counts earlier sections in the same chapter via `countLabels()`.
- Resolves internal `@def-`, `@eq-`, `@fig-`, `@tbl-`, and external `@sec-` cross-references, and resolves `[@key]` citations against `references.bib` through `web/src/lib/bibliography.ts` (cached by file `mtime`).
- Rewrites relative `.qmd` links to `/notes/<id>` (or `/concepts/<id>` on concept pages) and collects level-2 and level-3 headings for the `OnThisPage` sidebar.

## Alphabetical Source Grouping

Volume syllabus pages render book reference lists through `web/src/lib/sources.ts` and `web/src/components/source-groups.tsx`. `GROUPING_THRESHOLD` equals `40`. When a volume declares 40 or fewer sources, `/books/[name]` renders a flat `Code` and `Book` table.

When a volume declares more than 40 sources, `groupSources()` sorts entries alphabetically by the first letter of each `code`. `interpretability-and-alignment` triggers this mode with 404 sources, and `SourceGroups` renders one collapsible `<details>` block per letter (`A · N`). Section and chapter source codes link to `#source-<code>`. When a user opens that hash, `SourceGroups` opens the parent `<details>` element and scrolls to that row.

## Interactive Concept Map

`/concepts/map` builds graph data on the server through `buildConceptGraph()` in `web/src/lib/concept-map.ts` and renders it on the client through `ConceptMap` in `web/src/components/concept-map.tsx`.

- **Nodes**: Each canonical concept appears as a circle whose radius scales with its direct dependent count (`11 + min(10, sqrt(dependentCount) * 3)`). Concepts with `root: true` display an extra outer double ring (`atlas-map-root-ring`). Book sections that declare valid `concepts:` treatments appear as square nodes (`radius: 8`).
- **Edges**: Concept edges represent `depends-on` (with arrowheads), `related`, and `broader`. Section treatment edges connect each section square to its target concept circle with one of the five roles (`introduces`, `formalizes`, `applies`, `reviews`, or `assumes`).
- **Simulation and controls**: `d3-force` runs link, charge, collision, center, and axis forces on a `1200 × 680` SVG canvas. When `prefers-reduced-motion: reduce` is active, the component computes 350 ticks synchronously instead of animation frames. Toolbar buttons toggle book-section squares ("Book sections"), zoom in or out (`+`, `−`), and reset the viewport. Users can also zoom by scroll wheel, drag the canvas or nodes, click nodes, and open focused nodes with `Enter` or `Space`.
- **Highlight traversal and accessibility**: Hover or keyboard focus invokes `graphHighlight()`. On a concept node, traversal highlights upstream `depends-on` prerequisites, downstream `depends-on` dependents, and connected section treatments while unrelated nodes dim. On a section node, traversal highlights every concept that the section treats. A live detail bar reports the focused node's summary and dependent count, and a collapsible "Node links" list provides direct links to every visible node.

## Legacy Route Redirects

`web/next.config.ts` declares seven non-permanent (`permanent: false`) redirects so bookmarks from the static Quarto site resolve directly to Next.js routes.

| Source Path | Destination Path |
|---|---|
| `/books` | `/` |
| `/index.html` | `/` |
| `/notes.html` | `/notes` |
| `/books/index.html` | `/` |
| `/books/:name.html` | `/books/:name` |
| `/notes/:id.html` | `/notes/:id` |
| `/browse/:page.html` | `/browse/:page` |
