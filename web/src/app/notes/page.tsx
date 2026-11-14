import type { Metadata } from "next";
import Link from "next/link";
import { AtlasCounts } from "@/components/counts";
import { SiteFrame } from "@/components/site-frame";
import { readAtlas } from "@/lib/content";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Notes" };

export default function NotesPage() {
  const { volumes, notes } = readAtlas();
  const sorted = [...notes.values()].sort((a, b) => a.title.localeCompare(b.title));
  return (
    <SiteFrame status={<AtlasCounts volumes={volumes} notes={notes} />}>
      <div className="atlas-page">
        <article className="atlas-main">
          <h1 className="atlas-title">Notes</h1>
          {sorted.length ? (
            <table className="sb-table atlas-table">
              <thead>
                <tr>
                  <th scope="col">Note</th>
                  <th scope="col">Type</th>
                  <th scope="col">Tags</th>
                  <th scope="col">Created</th>
                </tr>
              </thead>
              <tbody>
                {sorted.map((note) => (
                  <tr key={note.id}>
                    <td>
                      <Link href={`/notes/${note.id}`}>{note.title}</Link>
                    </td>
                    <td>{note.type}</td>
                    <td>{note.tags.join(", ")}</td>
                    <td className="atlas-mono">{note.created ?? ""}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="atlas-empty">
              There are no notes yet. Each note is a .qmd file in the notes folder, and the README describes the
              format.
            </p>
          )}
        </article>
      </div>
    </SiteFrame>
  );
}
