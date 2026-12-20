---
kind: index
---

# Web Interface

The primary Atlas web interface is a Next.js App Router application (`@atlas/web`, Next.js `16.4.6`, React `19.2.8`, TypeScript strict mode) under `web/`. It binds to `127.0.0.1:4410` and renders books, notes, canonical concepts, an interactive concept map, and vector figures directly from repository files.

```mermaid
flowchart LR
    req["HTTP Request (127.0.0.1:4410)"] --> router["App Router (force-dynamic)"]
    router --> loader["web/src/lib/content.ts"]
    loader -->|reads per request| disk["volumes/, notes/, concepts/, references.bib"]
    loader --> md["web/src/lib/markdown.ts (KaTeX)"]
    loader --> cmap["web/src/lib/concept-map.ts (d3-force)"]
    md & cmap --> ui["Compass UI and Sternbild 1.0.0"]
    fig["figures/out/*.svg"] --> router
```

Per-request server flow from repository sources through TypeScript parsers to rendered pages.

## Live Disk Loading

Every App Router page in `web/src/app/` exports `export const dynamic = "force-dynamic"` and calls `readAtlas()`, `findVolume()`, or `loadNotes()` per request. `atlasRoot()` resolves `ATLAS_ROOT` or the parent directory above `web/`, and both `atlasRoot()` and `bibliography()` mark dynamic filesystem paths with `/*turbopackIgnore: true*/`. As a result, Next.js never bundles repository content at build time. Edits to notes, concepts, or volumes appear on the next browser refresh without a rebuild.

`web/next.config.ts` sets `outputFileTracingRoot` to the repository root and configures `images: { unoptimized: true }`. Figure requests hit `/figures/out/[name]`, which reads from `figures/out/` with `Cache-Control: no-store`. [Routes and Concept Map](routes-and-concept-map.md) documents every route, Markdown transform, and map interaction.

## Vendored Design System

Atlas shares Compass's interface design through self-contained vendored files under `web/vendor/` so `web/` builds without Compass on disk. `web/vendor/compass-ui/` holds the vendored UI primitives, shell chrome, keyboard helpers, and `learn` and `dark` theme stylesheets, while `web/vendor/compass-ui/index.ts` exports the subset that Atlas consumes.

`web/src/app/layout.tsx` loads `@fontsource/source-code-pro`, `katex/dist/katex.min.css`, the Compass stylesheets, and `https://sternbild-org.github.io/organization/design/1.0.0/sternbild.css`. `DEFAULT_THEME` defaults to the light `learn` theme, and `THEME_SCRIPT` applies the stored `compass:theme` preference before first paint. `ThemeSwitch` in `SiteFrame` switches between `learn` and `dark`.

## Central Brand Assets

Atlas loads the Sternbild `1.0.0` design tokens and webfonts from the central `organization` host instead of vendored copies. `web/src/app/layout.tsx` links `https://sternbild-org.github.io/organization/design/1.0.0/sternbild.css`, which resolves `SternbildDisplay-Regular.woff2` and `IBMPlexSansCondensed-Regular.ttf` from the same host. `web/src/components/site.css` loads `AtlasDisplay-Regular.woff2` from `https://sternbild-org.github.io/organization/assets/fonts/AtlasDisplay-Regular.woff2`.
