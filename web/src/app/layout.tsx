import "@fontsource/source-code-pro/400.css";
import "katex/dist/katex.min.css";
import "../../vendor/compass-ui/styles.css";
import "../../vendor/compass-ui/themes/learn.css";
import "../../vendor/compass-ui/themes/dark.css";
import "../../vendor/compass-ui/frame.css";
import "@/components/site.css";
import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";
import { DEFAULT_THEME, THEME_SCRIPT } from "@compass-ui";
import { MARK_SRC } from "@/components/site-frame";

export const metadata: Metadata = {
  title: { default: "Atlas", template: "%s · Atlas" },
  description: "Sternbild's knowledge base of notes and the books that put them in order.",
  icons: { icon: [{ url: MARK_SRC, type: "image/svg+xml" }] },
};

export const viewport: Viewport = { colorScheme: "light dark" };

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    // The stored theme is applied by the script below before the first paint, so the attribute may differ from
    // what the server rendered.
    <html lang="en" data-theme={DEFAULT_THEME} suppressHydrationWarning>
      <head>
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
        {/* The pinned Sternbild release: the roles, the display and text faces, loaded from organization. */}
        {/* eslint-disable-next-line @next/next/no-css-tags */}
        <link rel="stylesheet" href="https://sternbild-org.github.io/organization/design/1.0.0/sternbild.css" />
      </head>
      <body>{children}</body>
    </html>
  );
}
