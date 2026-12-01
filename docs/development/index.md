---
kind: index
---

# Development

Development covers Python environment setup, source validation, figure generation, Quarto and LuaLaTeX builds, Next.js web workflows, automated tests, and documentation checks.

```mermaid
flowchart LR
    py["Python and atlas CLI"] -->|check, figures, pytest| pyout["Validated Sources and Figures"]
    pyout -->|site and tome| pub["Quarto Site and PDF Tomes"]
    web["Next.js Web App (web/)"] -->|assets, check, build| webapp["Live Server (127.0.0.1:4410)"]
    docs["Markdown Sources (docs/)"] -->|check-headings and mkdocs| docsite["Docs Site (build/docs-site)"]
```

Local development and verification paths across Python tools, the Next.js web application, and MkDocs documentation.

## Python and Publishing Workflow

`pyproject.toml` configures the `atlas` Python package (`requires-python >=3.12`) with `pyyaml`, `matplotlib`, and `pytest` managed via `uv`. Contributors validate sources with `uv run atlas check`, run all 43 tests with `uv run pytest`, and generate figures with `uv run atlas figures`. When Quarto and a TeX distribution exist locally, `atlas site` and `atlas tome` build static HTML and PDF books. [Development Basics](development-basics.md) lists all requirements and commands.

## Web Application and Documentation

The live Next.js site in `web/` requires Node.js `>=22.12.0` and exposes `npm run dev`, `npm run check` (strict TypeScript check plus 31 `node:test` tests), and `npm run build`. Documentation lives under `docs/` and builds in strict mode through `uv run --no-project --python 3.12` with pinned `sternbild-docs` and MkDocs packages. Every documentation heading must pass `sternbild-docs check-headings` before publication.
