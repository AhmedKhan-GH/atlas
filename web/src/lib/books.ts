/**
 * The Books pages as data: the shelf rows and a book's parts, chapters and lessons with their anchors and the
 * contents list beside them. The rules are atlas/books.py's.
 */
import { slugger } from "./attributes.ts";
import {
  allChapters,
  coverSpec,
  defaultDescription,
  isPlanned,
  sections,
  sizeLabel,
  writtenSections,
  type Chapter,
  type CoverSpec,
  type Note,
  type Section,
  type Shelf,
  type Volume,
} from "./content.ts";

export type ContentsEntry = { id: string; label: string; depth: 1 | 2 };

export type LessonView = {
  id: string;
  number: string;
  title: string;
  /** The note's page, once the note exists. */
  href: string | null;
  /** "V" and "SV", or "SV" alone; empty when the book does not show languages. */
  languages: string[];
  sources: string;
  summary: string;
  tags: string[];
  planned: boolean;
};

export type ChapterView = {
  id: string;
  heading: string;
  sources: string;
  opening: string;
  lessons: LessonView[];
  /** Notes listed by an old-format chapter that exist. */
  notes: { id: string; title: string }[];
};

export type PartView = { id: string; heading: string; purpose: string; chapters: ChapterView[] };

export type BookView = {
  volume: Volume;
  parts: PartView[];
  /** Chapters of the original format, outside any part. */
  chapters: ChapterView[];
  contents: ContentsEntry[];
  /** The widest lesson number, in characters, so titles line up. */
  numberWidth: number;
};

export function partId(number: string, title: string): string {
  return number ? `part-${number.toLowerCase()}` : title.toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");
}

export function chapterHeading(chapter: Chapter): string {
  return chapter.number !== null ? `${chapter.number}. ${chapter.title}` : chapter.title;
}

/** The languages a section covers: SystemVerilog alone, or Verilog with SystemVerilog alongside. */
export function languageBadges(section: Section, chapter: Chapter): string[] {
  return section.svOnly || chapter.svOnly ? ["SV"] : ["V", "SV"];
}

function lessonView(section: Section, chapter: Chapter, volume: Volume, notes: ReadonlyMap<string, Note>): LessonView {
  const written = notes.has(section.id);
  return {
    id: section.id,
    number: section.number,
    title: section.title,
    href: written ? `/notes/${section.id}` : null,
    languages: volume.languages ? languageBadges(section, chapter) : [],
    sources: section.sources,
    summary: section.summary,
    tags: section.compass,
    planned: isPlanned(section) && !written,
  };
}

export function bookView(volume: Volume, notes: ReadonlyMap<string, Note>): BookView {
  const slug = slugger();
  const contents: ContentsEntry[] = [];
  if (volume.sources.length) contents.push({ id: slug("sources"), label: "Sources", depth: 1 });
  const chapterView = (chapter: Chapter, depth: 1 | 2): ChapterView => {
    const heading = chapterHeading(chapter);
    const id = slug(heading);
    contents.push({ id, label: heading, depth });
    return {
      id,
      heading,
      sources: chapter.sources,
      opening: chapter.opening,
      lessons: chapter.sections.map((section) => lessonView(section, chapter, volume, notes)),
      notes: chapter.notes.flatMap((id) => {
        const note = notes.get(id);
        return note ? [{ id, title: note.title }] : [];
      }),
    };
  };
  const parts = volume.parts.map((part) => {
    const heading = part.number ? `Part ${part.number}. ${part.title}` : part.title;
    const id = partId(part.number, part.title);
    slug(id);
    contents.push({ id, label: heading, depth: 1 });
    return { id, heading, purpose: part.purpose, chapters: part.chapters.map((chapter) => chapterView(chapter, 2)) };
  });
  const chapters = volume.chapters.map((chapter) => chapterView(chapter, 1));
  const numberWidth = Math.max(3, ...allChapters(volume).flatMap((c) => c.sections.map((s) => s.number.length)));
  return { volume, parts, chapters, contents, numberWidth };
}

export type ShelfRow = {
  name: string;
  title: string;
  description: string;
  size: string;
  written: number;
  total: number;
  cover: CoverSpec | null;
};

export type ShelfView = { title: string; books: ShelfRow[] };

/** Each shelf with a row per book. A volume not on a shelf has its own page but no row. */
export function shelfViews(shelves: Shelf[], volumes: Volume[], notes: ReadonlyMap<string, Note>): ShelfView[] {
  const byName = new Map(volumes.map((volume) => [volume.name, volume]));
  return shelves
    .map((shelf) => ({
      title: shelf.title,
      books: shelf.books.flatMap((book) => {
        const volume = byName.get(book.name);
        if (!volume) return [];
        return [
          {
            name: volume.name,
            title: volume.title,
            description: book.description || defaultDescription(volume),
            size: sizeLabel(volume),
            written: writtenSections(volume, notes),
            total: sections(volume).length,
            cover: coverSpec(volume),
          },
        ];
      }),
    }))
    .filter((shelf) => shelf.books.length);
}
