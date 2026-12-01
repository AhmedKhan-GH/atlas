# Publishing Pipeline

Atlas turns plain-text sources into validated metadata, dual-format vector figures, LuaLaTeX PDF tomes, and two web interfaces. `atlas build` runs validation, figure generation, static Quarto site assembly, and PDF tome compilation in sequence, and it stops immediately if `atlas check` reports any problem.

## Source Validation

`atlas check` calls `atlas.check.check(root)` from anywhere inside the repository after `root_dir()` locates a parent folder that holds both `notes/` and `quarto/`. The command prints each violation as `file: message` on standard error and exits with code 0 on success or code 1 on failure.

Validation checks four source layers without text heuristics:

- **Canonical concepts (`concepts/*.qmd`)**: Every required key in `CONCEPT_FIELDS` exists, each unique `id` matches `^[a-z0-9][a-z0-9-]*$` and its filename, and all link targets exist. Roots declare no `depends_on` entries, and `depends_on` forms an acyclic graph to a root.
- **Atomic notes (`notes/*.qmd`)**: Every note declares a valid unique `id` equal to `<id>.qmd`, a title, a `type` in `TYPES`, and relations in `RELATIONS`. Frontmatter links and inline `[text](id.qmd)` links must point to valid note IDs.
- **Volumes (`volumes/*.yml`)**: Every volume holds at least one titled chapter with unique valid note IDs. Section IDs are globally unique across all volumes, statuses belong to `SECTION_STATUSES`, and non-planned sections have a note file.
- **Shelf index (`volumes/shelves.yml`)**: Every shelf has a title, and every listed book name matches a volume file in `volumes/`.

## Dual-Format Figures

Notes and canonical concepts reference figures without a file extension through `![Caption](/figures/out/<name>){#fig-...}`. This convention lets one Markdown source serve web browsers and print PDFs with format-appropriate vector graphics.

`atlas figures` executes every script in `figures/*.py` in sorted order with `MPLBACKEND=Agg` and `ATLAS_FIGURES_OUT` set to `<root>/figures/out`. Each script builds a Matplotlib figure and calls `atlas.figures.save(fig, name)`, which writes both `<name>.svg` and `<name>.pdf` with `bbox_inches="tight"`. Thirteen scripts currently emit 37 `.svg` files and 37 `.pdf` files into `figures/out/`.

Downstream renderers select the extension automatically. Static Quarto HTML (`quarto/site.yml`) sets `default-image-extension: svg`, the Next.js route `/figures/out/[name]` resolves extensionless names to `<name>.svg`, and Quarto PDF (`quarto/tome.yml`) sets `default-image-extension: pdf`.

## PDF Tome Assembly

`atlas tome [VOLUME...]` compiles one or more volumes into print PDFs at `_build/<volume>.pdf`. When no volume name appears on the command line, the CLI iterates across every volume in `volumes/`.

Before assembly, `atlas.books.tome_volume()` filters each volume. Chapter-list volumes pass through unchanged, while `parts` volumes keep only chapters that contain non-planned sections or chapter notes. If a volume has zero non-planned sections, `tome_volume()` returns `None` and the CLI skips it. Currently `interpretability-and-alignment` holds 15 `draft` sections ready for tome builds. By contrast, `arithmetic-to-tensors` holds three files in `notes/` whose YAML entries keep `status: planned`, and thus `tome_volume()` skips it.

For each buildable volume, `atlas/tome.py` clears `_build/tome/<volume>/` through `fresh_dir()`, which rejects any path outside `_build/`. It copies `references.bib`, `quarto/*.css`, `figures/out/`, and `latex/` into the staging folder. Then `atlas/fonts.py` fetches `SternbildDisplay-Regular.otf`, `AtlasDisplay-Regular.otf`, and `COPYRIGHT-atlasdisplay.txt` from `STERNBILD_FONTS_DIR` or `https://ahmedkhan-gh.github.io/organization/assets/fonts/`. It checks each file against its pinned SHA-256 digest before it writes to `_build/fonts/`, and it copies the verified files into `latex/fonts/` inside the staging folder. When `latex/covers/<volume>.pdf` exists, `assemble()` copies it to `latex/cover.pdf` and emits eight LaTeX macros into `latex/metadata.tex`. It then appends `latex/metadata.tex` and `latex/frontmatter.tex` to the Quarto header list.

`tome.py` writes `index.qmd` for the preface and one file per chapter with an unnumbered `Chapter overview` list. It also writes `references.qmd` when `references.bib` contains BibTeX entries. Before each note joins its chapter, `atlas/text.py` applies seven deterministic transforms:

| Function | Transform |
|---|---|
| `label_display_equations` | Adds `#eq-display-<note_id>-<count>` to every unlabeled display equation outside code fences. |
| `keep_contents_together` | Prepends `\Needspace{12\baselineskip}` before `.atlas-section-contents` blocks. |
| `style_vocabulary` | Converts `\| Term \| Formal definition \|` tables into styled LaTeX `longtable` blocks. |
| `figures_relative_to` | Rewrites `/figures/` image paths to `../figures/` for chapter files one folder down. |
| `links_to_refs` | Rewrites in-volume note links to `@sec-<id>` or `[text](#sec-<id>)` and drops out-of-volume links to plain text. |
| `shift_headings` | Pushes note headings down one level outside code fences so the note title sits at level 2. |
| `unnumber_headings` | Appends `{.unnumbered}` to interior note headings so numbers like `1.2.1` belong to blocks. |

`quarto/tome.yml` configures `lualatex` with KOMA-Script `scrbook`, `paper=170mm:240mm`, `DIV=11`, `BCOR=6mm`, `open=any`, `11pt`, and `EB Garamond`. `latex/preamble.tex` sets KOMA fonts, reserves `SternbildDisplay-Regular.otf` and `AtlasDisplay-Regular.otf` for the lockups in `latex/frontmatter.tex`, and sets `\qedsymbol` to a filled square. It binds `definition`, `lemma`, `proposition`, `theorem`, `corollary`, `example`, `exercise`, `refremark`, and `refsolution` counters to `section`, while equations, figures, and tables count per chapter. `atlas/build.py` adds `/Library/TeX/texbin` to `PATH` and runs `quarto render <dest> --to pdf`. After rendering finishes, `atlas/cli.py` copies `_build/tome/<volume>/_book/<volume>.pdf` to `_build/<volume>.pdf`.

## Web Publishing Paths

Atlas maintains two web paths over the same repository sources. The primary interface is the Next.js application in `web/`, bound to `http://127.0.0.1:4410`. It reads `volumes/`, `notes/`, `concepts/`, `figures/out/`, and `references.bib` directly from disk on every request. [Web Interface](../web/index.md) and [Routes and Concept Map](../web/routes-and-concept-map.md) document the Next.js routes, KaTeX renderer, and interactive concept map.

The Python CLI retains `atlas site` (`atlas/site.py` and `atlas/theme.py`) to build a static Quarto HTML website. `site.assemble()` clears `_build/site/` and copies shared assets alongside `quarto/theme/`, while `apply_theme()` links `https://ahmedkhan-gh.github.io/organization/design/1.0.0/sternbild.css` before the local `learn`, `dark`, and `atlas.css` stylesheets. It writes `.qmd` pages for notes with `Connections` backlinks, canonical concepts, shelves, volumes, a type index, and a Mermaid flowchart map. Then `quarto render` writes `_build/site/_site/index.html`, or `quarto preview` serves live reload under `--preview`. `web/next.config.ts` maps legacy `.html` URLs from this static site to Next.js routes through non-permanent redirects.
