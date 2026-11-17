import fs from "node:fs";
import path from "node:path";

import { atlasRoot } from "./content";

/** One entry of references.bib, as much as a citation needs. */
export type BibEntry = { key: string; authors: string[]; year: string; title: string };

let cache: { file: string; mtime: number; entries: Map<string, BibEntry> } | null = null;

/** The entries of references.bib at the repository's root, read again whenever the file changes. */
export function bibliography(): Map<string, BibEntry> {
  const file = path.join(/*turbopackIgnore: true*/ atlasRoot(), "references.bib");
  let mtime: number;
  try {
    mtime = fs.statSync(file).mtimeMs;
  } catch {
    return new Map();
  }
  if (cache?.file === file && cache.mtime === mtime) return cache.entries;
  const entries = parseBib(fs.readFileSync(file, "utf8"));
  cache = { file, mtime, entries };
  return entries;
}

/** Parses the entries of a BibTeX file into keys, authors' family names, years and titles. */
export function parseBib(source: string): Map<string, BibEntry> {
  const entries = new Map<string, BibEntry>();
  for (const match of source.matchAll(/@\w+\s*\{\s*([^,\s]+)\s*,([\s\S]*?)\n\}/g)) {
    const key = match[1]!;
    const body = match[2]!;
    const field = (name: string) => {
      const found = new RegExp(`\\b${name}\\s*=\\s*(\\{((?:[^{}]|\\{[^{}]*\\})*)\\}|"([^"]*)"|(\\d+))`, "i").exec(body);
      return (found?.[2] ?? found?.[3] ?? found?.[4] ?? "").replace(/[{}]/g, "").trim();
    };
    const authors = field("author")
      .split(/\s+and\s+/)
      .map((name) => (name.includes(",") ? name.split(",")[0]! : name.split(/\s+/).at(-1)!).trim())
      .filter(Boolean);
    entries.set(key, { key, authors, year: field("year"), title: field("title") });
  }
  return entries;
}

/** "Stewart", "Stewart and Clegg", "Stewart, Clegg and Watson"; four or more authors are "Stewart et al.". */
export function authorList(authors: string[]): string {
  if (authors.length <= 1) return authors[0] ?? "";
  if (authors.length > 3) return `${authors[0]} et al.`;
  return `${authors.slice(0, -1).join(", ")} and ${authors.at(-1)}`;
}
