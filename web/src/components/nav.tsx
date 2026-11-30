"use client";
import Link from "next/link";
import { usePathname } from "next/navigation";

const SECTIONS = [
  { href: "/", label: "Books", matches: (path: string) => path === "/" || path.startsWith("/books") },
  { href: "/notes", label: "Notes", matches: (path: string) => path.startsWith("/notes") },
  { href: "/concepts", label: "Concepts", matches: (path: string) => path.startsWith("/concepts") },
  { href: "/browse/types", label: "By type", matches: (path: string) => path.startsWith("/browse/types") },
  { href: "/browse/map", label: "Map", matches: (path: string) => path.startsWith("/browse/map") },
];

/** The sections of the site in the command bar; the current one is underlined in bronze. */
export function Nav() {
  const path = usePathname();
  return (
    <nav className="atlas-nav" aria-label="Sections">
      {SECTIONS.map((section) => (
        <Link key={section.href} href={section.href} aria-current={section.matches(path) ? "page" : undefined}>
          {section.label}
        </Link>
      ))}
    </nav>
  );
}
