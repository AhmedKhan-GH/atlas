---
kind: procedure
---

# Development Basics

Sync the Python environment, validate sources, run Python and web tests, render figures or tomes, launch the web server, and verify the documentation site.

```mermaid
sequenceDiagram
    participant D as Developer
    participant P as Python and Atlas CLI
    participant W as Next.js Web App
    participant M as Sternbild Docs and MkDocs
    D->>P: uv sync, atlas check, pytest
    P-->>D: sources and 43 tests pass
    D->>W: npm run check and npm run build
    W-->>D: types, 31 tests, and build pass
    D->>M: sternbild-docs check-headings
    M-->>D: headings valid
    D->>M: mkdocs build --strict
    M-->>D: build/docs-site ready
```

Local verification sequence across Python tools, the Next.js web application, `sternbild-docs`, and MkDocs.

## Requirements

The table lists the tools needed for local development, tests, PDF tomes, and documentation builds.

| Requirement | Detail |
|---|---|
| Python | Python `>=3.12` for the `atlas` package, figure scripts, and documentation commands |
| `uv` | Manages the Python environment (`uv sync`, `uv run`) and isolated documentation tool runs |
| Node.js | Node.js `>=22.12.0` and `npm` for the Next.js web application in `web/` |
| Quarto | Required for `atlas site` and `atlas tome` rendering |
| LuaLaTeX | TeX distribution such as MacTeX or TinyTeX for `atlas tome` PDF builds (`atlas/build.py` adds `/Library/TeX/texbin` to `PATH`) |

## Steps

### Python Setup and Verification

1. Install Python dependencies from the repository root.

    ```bash
    uv sync
    ```

2. Validate every concept page, note, volume YAML file, and shelf entry.

    ```bash
    uv run atlas check
    ```

3. Run all 43 Python unit tests across the five files in `tests/`.

    ```bash
    uv run pytest
    ```

The Python suite checks note and volume validation, heading and equation transforms, shelf rules, concept DAG invariants, Sternbild Quarto themes, cover parity, and frontmatter macros.

### Figures, Static Site, and PDF Tomes

1. Render all Matplotlib scripts in `figures/*.py` to SVG and PDF outputs under `figures/out/`.

    ```bash
    uv run atlas figures
    ```

2. Assemble and render the static Quarto HTML site to `_build/site/_site/index.html`.

    ```bash
    uv run atlas site
    ```

    Pass `--preview` to `uv run atlas site --preview` for live reload on changes.

3. Assemble and compile one volume or every volume with written sections to `_build/<volume>.pdf`.

    ```bash
    uv run atlas tome interpretability-and-alignment
    ```

    Omit the volume name (`uv run atlas tome`) to compile every volume that has non-planned sections, or run `uv run atlas build` to run `check`, `figures`, `site`, and `tome` in sequence.

### Web Application

1. Install Node.js dependencies inside `web/`.

    ```bash
    npm --prefix web install
    ```

2. Run TypeScript strict checks and all 31 `node:test` tests across `web/test/`.

    ```bash
    npm --prefix web run check
    ```

3. Start the live Next.js development server at `http://127.0.0.1:4410`.

    ```bash
    npm --prefix web run dev
    ```

    The `predev` hook runs `npm run assets`, which checks `SHA256SUMS` and syncs Sternbild `1.0.0` assets into `web/public/sternbild/`.

4. Create a production build and serve it on the same port.

    ```bash
    npm --prefix web run build
    npm --prefix web start
    ```

### Documentation Checks and Build

1. Check every Markdown heading under `docs/` against the Title Case rule.

    ```bash
    uv run --no-project --python 3.12 \
      --with "git+https://github.com/AhmedKhan-GH/organization@docs-v2.3.4#subdirectory=packages/sternbild-docs" \
      sternbild-docs check-headings
    ```

    ```text
    0 of N docs headings break the title rule
    ```

2. Serve the documentation site locally with live reload for edits.

    ```bash
    uv run --no-project --python 3.12 \
      --with mkdocs==1.6.1 \
      --with mkdocs-material==9.8.1 \
      --with mkdocs-awesome-nav==3.3.0 \
      --with pymdown-extensions==13.1 \
      --with "git+https://github.com/AhmedKhan-GH/organization@docs-v2.3.4#subdirectory=packages/sternbild-docs" \
      mkdocs serve
    ```

3. Build the documentation site in strict mode to `build/docs-site`.

    ```bash
    uv run --no-project --python 3.12 \
      --with mkdocs==1.6.1 \
      --with mkdocs-material==9.8.1 \
      --with mkdocs-awesome-nav==3.3.0 \
      --with pymdown-extensions==13.1 \
      --with "git+https://github.com/AhmedKhan-GH/organization@docs-v2.3.4#subdirectory=packages/sternbild-docs" \
      mkdocs build --strict -d build/docs-site
    ```

`mkdocs.yml` sets `validation.anchors: warn`. Thus `--strict` fails on any broken internal link or absent heading anchor.

## Result

`uv run atlas check` prints `check: ok`, `uv run pytest` passes all 43 tests, and `npm --prefix web run check` passes type checks and all 31 web tests. Zero documentation headings fail `sternbild-docs check-headings`, and MkDocs writes the static site to `build/docs-site` with exit code 0.

## Errors

| Symptom | Cause | Remedy |
|---|---|---|
| `atlas check` exits 1 | Invalid ID, broken link, cycle in `depends_on`, or absent note for a non-planned section | Fix each reported `file: message` entry and rerun `uv run atlas check` |
| `atlas tome` skips a volume | Every section in a `parts` volume still carries `status: planned` | Update written section entries to `draft` or `written` in `volumes/<name>.yml` |
| Quarto not found | Quarto binary is absent from `PATH` and `~/.local/bin/quarto` | Install Quarto and rerun `uv run atlas site` or `uv run atlas tome` |
| `sync-assets.mjs` throws checksum error | File inside `web/vendor/sternbild/1.0.0/` differs from `SHA256SUMS` | Restore the clean vendored files and rerun `npm --prefix web run assets` |
| Heading check exits 1 | Heading breaks Title Case, starts with an article, or holds a colon | Rewrite the heading as a Title Case noun phrase without articles or colons |
| Strict build fails on link or anchor | Internal link targets an absent page or heading anchor | Fix the target path or heading anchor in Markdown and rebuild |
