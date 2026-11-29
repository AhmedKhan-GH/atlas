import Link from "next/link";
import type { ReactNode } from "react";
import { AppFrame, CommandBar, Spacer, StatusBar, StatusItem, ThemeSwitch, Wordmark } from "@compass-ui";
import { Nav } from "./nav";

/** The Atlas icon, served from the central organization assets URL. */
export const MARK_SRC = "https://ahmedkhan-gh.github.io/organization/assets/atlas-icon-minerals.svg";

/**
 * The frame of every page, as Compass draws it: the command bar with the mark, the wordmark and the sections, the
 * page, and the status bar with the counts and the theme setting. The page scrolls as a document, with both bars
 * held in view.
 */
export function SiteFrame({ status, children }: { status?: ReactNode; children: ReactNode }) {
  return (
    <AppFrame
      className="atlas-frame"
      commandBar={
        <CommandBar>
          <Link href="/" className="sb-wordmark-link brand">
            {/* eslint-disable-next-line @next/next/no-img-element */}
            <img src={MARK_SRC} alt="" width={32} height={32} className="brand-mark" />
            <Wordmark>Atlas</Wordmark>
          </Link>
          <Nav />
        </CommandBar>
      }
      statusBar={
        <StatusBar>
          {status}
          <Spacer />
          <StatusItem>
            <ThemeSwitch />
          </StatusItem>
        </StatusBar>
      }
    >
      {children}
    </AppFrame>
  );
}
