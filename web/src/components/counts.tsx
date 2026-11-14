import { StatusItem } from "@compass-ui";
import { plural, sections, type Note, type Volume } from "@/lib/content";

/** The size of Atlas in the status bar: books, their sections, and the notes written so far. */
export function AtlasCounts({ volumes, notes }: { volumes: Volume[]; notes: ReadonlyMap<string, Note> }) {
  const total = volumes.reduce((sum, volume) => sum + sections(volume).length, 0);
  return (
    <>
      <StatusItem>{plural(volumes.length, "book")}</StatusItem>
      <StatusItem>{plural(total, "section")}</StatusItem>
      <StatusItem>{plural(notes.size, "note")}</StatusItem>
    </>
  );
}
