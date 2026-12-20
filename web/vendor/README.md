# Vendored from Compass

Atlas shares Compass's look, so these files are copies from the Compass repository at commit
`e6b166f3fa09ad33aaf401aae2dbf114020668b1` ("Use the text face for headings; keep the display face for names"). They are copies, not
links: Atlas builds without Compass on disk. To update them, copy the same files from a newer Compass commit and
change the commit named here.

| Here | In Compass |
|---|---|
| `compass-ui/classes.ts`, `frame.tsx`, `controls.tsx`, `hooks.ts`, `keys.ts`, `theme.ts`, `status-mark.tsx`, `styles.css` | `packages/ui/src/` |
| `compass-ui/themes/learn.css`, `themes/dark.css` | `packages/ui/src/themes/` |
| `compass-ui/frame.css` | `apps/web/src/app/frame.css` |

Every copied file is unchanged. `compass-ui/index.ts` is Atlas's own: it exports only the pieces Atlas uses. The theme
is kept in local storage under Compass's key, `compass:theme`, because `theme.ts` is unchanged.

The Sternbild `1.0.0` design tokens (`sternbild.css`) and display/text fonts (`AtlasDisplay-Regular.woff2`,
`SternbildDisplay-Regular.woff2`, and `IBMPlexSansCondensed-Regular.ttf`) are not vendored here; the web app loads them
directly from `https://sternbild-org.github.io/organization/`.
