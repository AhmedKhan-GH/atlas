/** A note as the site shows it: its place in the books, its body with numbered blocks, and its connections. */
import { bodyLinks, placements, RELATION_NAMES, type Note, type Placement, type Volume } from "./content.ts";
import { prepare, renderNoteBody, type Reference, type Rendered } from "./markdown.ts";

/** For each note, the notes that point at it and how: by a typed link, or a mention in the text. */
export function backlinks(notes: ReadonlyMap<string, Note>): Map<string, { from: string; rel: string }[]> {
  const back = new Map<string, { from: string; rel: string }[]>();
  const add = (to: string, from: string, rel: string) => back.set(to, [...(back.get(to) ?? []), { from, rel }]);
  for (const note of notes.values()) {
    const typed = new Set(note.links.map((link) => link.to));
    for (const link of note.links) add(link.to, note.id, link.rel);
    for (const target of new Set(bodyLinks(note))) if (!typed.has(target)) add(target, note.id, "mentions");
  }
  return back;
}

export type Connection = { label: string; notes: { id: string; title: string }[] };

/** The note's typed links, grouped by relation, then the notes that link to it. Links to missing notes are left out. */
export function connections(note: Note, notes: ReadonlyMap<string, Note>, back: { from: string; rel: string }[]): Connection[] {
  const out: Connection[] = [];
  const byRelation = new Map<string, string[]>();
  for (const link of note.links) byRelation.set(link.rel, [...(byRelation.get(link.rel) ?? []), link.to]);
  const known = (ids: Iterable<string>) =>
    [...ids].flatMap((id) => {
      const target = notes.get(id);
      return target ? [{ id, title: target.title }] : [];
    });
  for (const [rel, targets] of byRelation) out.push({ label: RELATION_NAMES[rel] ?? rel, notes: known(targets) });
  if (back.length) out.push({ label: "Linked from", notes: known([...new Set(back.map((entry) => entry.from))].sort()) });
  return out.filter((connection) => connection.notes.length);
}

/** `@sec-<id>` names another note: "Section 1.2" when it is a numbered section of a book, otherwise its title. */
export function noteReferences(notes: ReadonlyMap<string, Note>, places: Map<string, Placement>) {
  return (id: string): Reference | undefined => {
    if (!id.startsWith("sec-")) return undefined;
    const target = id.slice(4);
    const note = notes.get(target);
    if (!note) return undefined;
    const number = places.get(target)?.section.number ?? "";
    return { label: number ? `Section ${number}` : note.title, number: number || note.title, href: `/notes/${target}` };
  };
}

/** Display equations and labelled figures and tables in a note's text, which the tomes number through the chapter. */
export function countLabels(body: string): { eq: number; fig: number; tbl: number } {
  const text = prepare(body).replace(/^(`{3,}|~{3,})[\s\S]*?^\1/gm, "");
  return {
    eq: (text.match(/^\s*\$\$\s*$/gm) ?? []).length / 2,
    fig: (text.match(/!\[[^\]]*\]\([^)]*\)\{#fig-[^}]*\}/g) ?? []).length,
    tbl: (text.match(/^:\s.*\{#tbl-[^}]*\}\s*$/gm) ?? []).length,
  };
}

export function renderNote(note: Note, notes: ReadonlyMap<string, Note>, volumes: Volume[]): Rendered & { place?: Placement } {
  const places = placements(volumes);
  const place = places.get(note.id);
  const before = { eq: 0, fig: 0, tbl: 0 };
  for (const section of place?.chapter.sections ?? []) {
    if (section.id === note.id) break;
    const earlier = notes.get(section.id);
    if (!earlier) continue;
    const counted = countLabels(earlier.body);
    before.eq += counted.eq;
    before.fig += counted.fig;
    before.tbl += counted.tbl;
  }
  const rendered = renderNoteBody(note.body, {
    section: place?.section.number ?? "",
    chapter: place?.chapter.number === null || place === undefined ? "" : String(place.chapter.number),
    before,
    external: noteReferences(notes, places),
  });
  return { ...rendered, place };
}
