/**
 * Reading the sources: notes, canonical concepts, volumes (a book's outline) and the shelves. This is the
 * TypeScript side of atlas/notes.py, atlas/concepts.py and atlas/books.py, and it reads the same files by the same rules. It reads
 * them on every request, so the YAML and the notes stay the only source and an edit shows on the next refresh.
 */
import fs from "node:fs";
import path from "node:path";
import { parse as parseYaml } from "yaml";
import { TREATMENT_ROLES, type TreatmentRole } from "./treatments.ts";

export { TREATMENT_ROLES } from "./treatments.ts";
export type { TreatmentRole } from "./treatments.ts";

export const TYPES = ["concept", "method", "result", "person", "project", "decision", "source"] as const;
export const RELATIONS = ["depends-on", "refines", "contradicts", "example-of", "part-of", "see-also"] as const;
export const RELATION_NAMES: Record<string, string> = {
  "depends-on": "Depends on",
  refines: "Refines",
  contradicts: "Contradicts",
  "example-of": "Example of",
  "part-of": "Part of",
  "see-also": "See also",
};
export const SHELVES = "shelves";

const FRONT = /^---\n([\s\S]*?)\n---[ \t]*\n?([\s\S]*)$/;
/** A link to another note is a plain relative link to its file: [text](note-id.qmd) or (note-id.qmd#part). */
export const NOTE_LINK = /\]\(([a-z0-9][a-z0-9-]*)\.qmd(#[^)\s]*)?\)/g;

/** A note or volume that can't be read. */
export class SourceError extends Error {}

export type Link = { to: string; rel: string };

export type Note = {
  id: string;
  title: string;
  type: string;
  path: string;
  body: string;
  tags: string[];
  links: Link[];
  status: string;
  created: string | null;
};

export type Concept = {
  id: string;
  title: string;
  summary: string;
  path: string;
  body: string;
  dependsOn: string[];
  related: string[];
  broader: string | null;
  root: boolean;
};

export type ConceptTreatment = { id: string; role: TreatmentRole };

export type Section = {
  id: string;
  title: string;
  number: string;
  sources: string;
  summary: string;
  svOnly: boolean;
  compass: string[];
  concepts: ConceptTreatment[];
  status: string;
};

export type Chapter = {
  title: string;
  notes: string[];
  opening: string;
  number: number | null;
  sources: string;
  svOnly: boolean;
  sections: Section[];
};

export type Part = { number: string; title: string; chapters: Chapter[]; purpose: string };

export type Source = { code: string; reference: string };

export type Frontmatter = {
  series: string;
  shortTitle: string;
  subtitle: string;
  edition: string;
  status: string;
  displayDate: string;
  notice: string;
};

export type CoverSpec = {
  figure: string;
  shortTitle: string;
  subtitle: string;
  overshoot: number;
};

/**
 * A book. The original format lists notes in `chapters`; the parts format holds `parts`, whose chapters hold
 * `sections`. `chapters` stays empty in the parts format; use allChapters().
 */
export type Volume = {
  name: string;
  title: string;
  path: string;
  chapters: Chapter[];
  subtitle: string | null;
  author: string | null;
  preface: string;
  parts: Part[];
  sources: Source[];
  reading: string;
  languages: boolean;
  frontmatter: Frontmatter | null;
  cover: string | null;
  coverOvershoot: number | null;
};

export type ShelfBook = { name: string; description: string };
export type Shelf = { title: string; books: ShelfBook[] };

/**
 * The Atlas repository: ATLAS_ROOT, or the folder above the web app. Its files are read while the site runs, never
 * bundled, so the build is told not to trace them.
 */
export function atlasRoot(): string {
  return path.resolve(/*turbopackIgnore: true*/ process.env.ATLAS_ROOT ?? path.join(process.cwd(), ".."));
}

const COVER_TITLE_OVERSHOOT: Readonly<Record<string, number>> = {
  algebra: 1,
};

const DEFAULT_VOLUME_COVERS: Readonly<Record<string, string>> = {
  "verilog-systemverilog": "rtl-design",
  "chip-design": "vlsi-design",
  "arithmetic-to-tensors": "algebra",
  "probability-and-statistics": "probability",
  "interpretability-and-alignment": "interpretability",
};

/** Composed cover data for a volume when public/covers/figures/<figure>.svg exists. */
export function coverSpec(volume: Volume): CoverSpec | null {
  const candidates = [volume.cover, volume.name, DEFAULT_VOLUME_COVERS[volume.name]];
  for (const key of candidates) {
    if (!key) continue;
    const file = path.join(/*turbopackIgnore: true*/ process.cwd(), "public", "covers", "figures", `${key}.svg`);
    if (fs.existsSync(file)) {
      return {
        figure: key,
        shortTitle: volume.frontmatter?.shortTitle || volume.title,
        subtitle: volume.frontmatter?.subtitle || volume.subtitle || "",
        overshoot: volume.coverOvershoot ?? COVER_TITLE_OVERSHOOT[key] ?? 0,
      };
    }
  }
  return null;
}

type Raw = Record<string, unknown>;

function isMapping(value: unknown): value is Raw {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

/** Python's str(value) for the values YAML gives, with a fallback for a missing key. */
function text(value: unknown, fallback = ""): string {
  if (value === undefined || value === null) return fallback;
  if (value instanceof Date) return value.toISOString().slice(0, 10);
  return String(value);
}

/** Python's `str(value or "")`. */
function textOr(value: unknown): string {
  return value ? text(value) : "";
}

function list(value: unknown): unknown[] {
  return Array.isArray(value) ? value : [];
}

/** Collapses runs of white space to single spaces and trims, as " ".join(s.split()) does. */
export function squash(value: string): string {
  return value.split(/\s+/).filter(Boolean).join(" ");
}

function readYaml(file: string): unknown {
  try {
    return parseYaml(fs.readFileSync(file, "utf8"));
  } catch (error) {
    throw new SourceError(`${file}: not valid YAML: ${(error as Error).message}`);
  }
}

export function splitFrontMatter(source: string, file: string): [Raw, string] {
  const match = FRONT.exec(source);
  if (!match) throw new SourceError(`${file}: no YAML header between --- lines`);
  let meta: unknown;
  try {
    meta = parseYaml(match[1] ?? "") ?? {};
  } catch (error) {
    throw new SourceError(`${file}: header is not valid YAML: ${(error as Error).message}`);
  }
  if (!isMapping(meta)) throw new SourceError(`${file}: header must be a mapping`);
  return [meta, match[2] ?? ""];
}

export function parseNote(source: string, file: string): Note {
  const [meta, body] = splitFrontMatter(source, file);
  const links = list(meta.links).map((raw) => {
    if (!isMapping(raw) || !("to" in raw)) throw new SourceError(`${file}: each link needs a 'to' (and a 'rel')`);
    return { to: text(raw.to), rel: text(raw.rel, "see-also") };
  });
  return {
    id: text(meta.id),
    title: text(meta.title),
    type: text(meta.type),
    path: file,
    body,
    tags: list(meta.tags).map((tag) => text(tag)),
    links,
    status: text(meta.status, "draft"),
    created: meta.created === undefined || meta.created === null ? null : text(meta.created),
  };
}

export function readNote(file: string): Note {
  return parseNote(fs.readFileSync(file, "utf8"), file);
}

export function parseConcept(source: string, file: string): Concept {
  const [meta, body] = splitFrontMatter(source, file);
  return {
    id: text(meta.id),
    title: text(meta.title),
    summary: text(meta.summary),
    path: file,
    body,
    dependsOn: list(meta.depends_on).map((target) => text(target)),
    related: list(meta.related).map((target) => text(target)),
    broader: meta.broader === undefined || meta.broader === null ? null : text(meta.broader),
    root: meta.root === true,
  };
}

export function readConcept(file: string): Concept {
  return parseConcept(fs.readFileSync(file, "utf8"), file);
}

/** Ids of the notes a note links to in its text. */
export function bodyLinks(note: Note): string[] {
  return [...note.body.matchAll(NOTE_LINK)].map((match) => match[1] ?? "");
}

function sortedFiles(folder: string, extension: string): string[] {
  if (!fs.existsSync(folder)) return [];
  return fs
    .readdirSync(folder)
    .filter((name) => name.endsWith(extension))
    .sort()
    .map((name) => path.join(folder, name));
}

export function notePaths(root: string): string[] {
  return sortedFiles(path.join(root, "notes"), ".qmd");
}

export function conceptPaths(root: string): string[] {
  return sortedFiles(path.join(root, "concepts"), ".qmd");
}

/** Every note under notes/, by id. Throws on unreadable files and on an id used twice. */
export function loadNotes(root: string): Map<string, Note> {
  const notes = new Map<string, Note>();
  for (const file of notePaths(root)) {
    const note = readNote(file);
    const other = notes.get(note.id);
    if (other) throw new SourceError(`${file}: id '${note.id}' is also used by ${other.path}`);
    notes.set(note.id, note);
  }
  return notes;
}

/** Every canonical concept under concepts/, by id. */
export function loadConcepts(root: string): Map<string, Concept> {
  const concepts = new Map<string, Concept>();
  for (const file of conceptPaths(root)) {
    const concept = readConcept(file);
    const other = concepts.get(concept.id);
    if (other) throw new SourceError(`${file}: id '${concept.id}' is also used by ${other.path}`);
    concepts.set(concept.id, concept);
  }
  return concepts;
}

function readSection(raw: Raw): Section {
  return {
    id: text(raw.id),
    title: text(raw.title),
    number: text(raw.number),
    sources: textOr(raw.sources),
    summary: textOr(raw.summary),
    svOnly: Boolean(raw.sv_only),
    compass: list(raw.compass).map((tag) => text(tag)),
    concepts: list(raw.concepts).flatMap((treatment) => {
      if (!isMapping(treatment)) return [];
      const role = text(treatment.role);
      return TREATMENT_ROLES.includes(role as TreatmentRole)
        ? [{ id: text(treatment.id), role: role as TreatmentRole }]
        : [];
    }),
    status: text(raw.status, "planned"),
  };
}

function readChapter(raw: Raw): Chapter {
  const number = raw.number;
  return {
    title: text(raw.title),
    notes: list(raw.notes).map((id) => text(id)),
    opening: textOr(raw.opening).trim(),
    number: number === undefined || number === null ? null : Math.trunc(Number(number)),
    sources: textOr(raw.sources),
    svOnly: Boolean(raw.sv_only),
    sections: list(raw.sections).filter(isMapping).map(readSection),
  };
}

function readFrontmatter(raw: unknown, file: string): Frontmatter | null {
  if (raw === undefined || raw === null) return null;
  if (!isMapping(raw)) throw new SourceError(`${file}: frontmatter must be a mapping`);
  const fields = ["series", "short_title", "subtitle", "edition", "status", "display_date", "notice"] as const;
  const missing = fields.filter((key) => !raw[key]);
  if (missing.length) throw new SourceError(`${file}: frontmatter is missing ${missing.join(", ")}`);
  return {
    series: text(raw.series),
    shortTitle: text(raw.short_title),
    subtitle: text(raw.subtitle),
    edition: text(raw.edition),
    status: text(raw.status),
    displayDate: text(raw.display_date),
    notice: text(raw.notice),
  };
}

export function readVolume(file: string): Volume {
  const data = readYaml(file) ?? {};
  if (!isMapping(data)) throw new SourceError(`${file}: a volume must be a mapping`);
  const name = path.basename(file, ".yml");
  return {
    name,
    title: text(data.title, name),
    path: file,
    chapters: list(data.chapters).filter(isMapping).map(readChapter),
    subtitle: data.subtitle ? text(data.subtitle) : null,
    author: data.author ? text(data.author) : null,
    preface: textOr(data.preface).trim(),
    parts: list(data.parts)
      .filter(isMapping)
      .map((raw) => ({
        number: text(raw.number),
        title: text(raw.title),
        chapters: list(raw.chapters).filter(isMapping).map(readChapter),
        purpose: squash(textOr(raw.purpose)),
      })),
    sources: list(data.sources)
      .filter(isMapping)
      .map((raw) => ({ code: text(raw.code), reference: text(raw.reference) })),
    reading: textOr(data.reading).trim(),
    languages: Boolean(data.languages),
    frontmatter: readFrontmatter(data.frontmatter, file),
    cover: data.cover ? text(data.cover) : null,
    coverOvershoot: data.cover_overshoot === undefined || data.cover_overshoot === null ? null : Number(data.cover_overshoot),
  };
}

/** Every volume file; shelves.yml lists the shelves of the Books page and is not a volume. */
export function volumePaths(root: string): string[] {
  return sortedFiles(path.join(root, "volumes"), ".yml").filter((file) => path.basename(file, ".yml") !== SHELVES);
}

export function loadVolumes(root: string): Volume[] {
  return volumePaths(root).map(readVolume);
}

/** The volume of that name, or null when there is no such file. */
export function findVolume(root: string, name: string): Volume | null {
  return volumePaths(root).includes(path.join(root, "volumes", `${name}.yml`))
    ? readVolume(path.join(root, "volumes", `${name}.yml`))
    : null;
}

export function shelvesPath(root: string): string {
  return path.join(root, "volumes", `${SHELVES}.yml`);
}

/** The shelves of the Books page, in order. A book is a volume name, or a mapping with a name and a description. */
export function readShelves(file: string): Shelf[] {
  if (!fs.existsSync(file)) return [];
  const data = readYaml(file) ?? {};
  if (!isMapping(data)) throw new SourceError(`${file}: must be a mapping with a 'shelves' list`);
  return list(data.shelves).map((raw) => {
    if (!isMapping(raw) || !raw.title) throw new SourceError(`${file}: each shelf needs a title`);
    const books = list(raw.books).map((item) => {
      if (typeof item === "string") return { name: item, description: "" };
      if (isMapping(item) && item.name) return { name: text(item.name), description: squash(textOr(item.description)) };
      throw new SourceError(`${file}: each book on shelf '${text(raw.title)}' needs a name`);
    });
    return { title: text(raw.title), books };
  });
}

export function allChapters(volume: Volume): Chapter[] {
  return [...volume.chapters, ...volume.parts.flatMap((part) => part.chapters)];
}

export function sections(volume: Volume): Section[] {
  return allChapters(volume).flatMap((chapter) => chapter.sections);
}

export function isPlanned(section: Section): boolean {
  return section.status === "planned";
}

function numberedChapters(volume: Volume): Chapter[] {
  const numbered = allChapters(volume).filter((chapter) => chapter.number !== null);
  return numbered.length ? numbered : allChapters(volume);
}

export function chapterCount(volume: Volume): number {
  return numberedChapters(volume).length;
}

/** Sections whose note exists. */
export function writtenSections(volume: Volume, notes: ReadonlyMap<string, Note>): number {
  return sections(volume).filter((section) => notes.has(section.id)).length;
}

export function plural(n: number, word: string): string {
  return n === 1 ? `${n} ${word}` : `${n} ${word}s`;
}

export function sizeLabel(volume: Volume): string {
  const all = sections(volume);
  if (all.length) return `${plural(chapterCount(volume), "chapter")} · ${plural(all.length, "section")}`;
  const chapters = numberedChapters(volume);
  const notes = chapters.reduce((sum, chapter) => sum + chapter.notes.length, 0);
  return `${plural(chapters.length, "chapter")} · ${plural(notes, "note")}`;
}

/** The first two sentences of the volume's preface, for a book the shelf file gives no description. */
export function defaultDescription(volume: Volume): string {
  return squash(volume.preface)
    .split(/(?<=[.!?])\s+/)
    .slice(0, 2)
    .join(" ");
}

/** Where a note sits in the books: its section, chapter and volume, when a section has the note's id. */
export type Placement = { volume: Volume; chapter: Chapter; section: Section };

export function placements(volumes: Volume[]): Map<string, Placement> {
  const out = new Map<string, Placement>();
  for (const volume of volumes)
    for (const chapter of allChapters(volume))
      for (const section of chapter.sections) if (!out.has(section.id)) out.set(section.id, { volume, chapter, section });
  return out;
}

/** Everything the pages need, read fresh from disk. */
export function readAtlas(root = atlasRoot()) {
  const volumes = loadVolumes(root);
  const notes = loadNotes(root);
  const concepts = loadConcepts(root);
  const shelves = readShelves(shelvesPath(root));
  return { root, volumes, notes, concepts, shelves };
}
