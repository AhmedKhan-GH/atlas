import type { Metadata } from "next";
import Link from "next/link";
import { AtlasCounts } from "@/components/counts";
import { SiteFrame } from "@/components/site-frame";
import { readAtlas, RELATION_NAMES } from "@/lib/content";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Map" };

/** How the notes build on each other. Until the map is drawn, each typed link is one row. */
export default function MapPage() {
  const { volumes, notes } = readAtlas();
  const links = [...notes.values()].flatMap((note) =>
    note.links.flatMap((link) => {
      const target = notes.get(link.to);
      return target ? [{ from: note, rel: link.rel, to: target }] : [];
    }),
  );
  return (
    <SiteFrame status={<AtlasCounts volumes={volumes} notes={notes} />}>
      <div className="atlas-page">
        <article className="atlas-main">
          <h1 className="atlas-title">Map</h1>
          {links.length ? (
            <table className="sb-table atlas-table">
              <thead>
                <tr>
                  <th scope="col">Note</th>
                  <th scope="col">Link</th>
                  <th scope="col">Note</th>
                </tr>
              </thead>
              <tbody>
                {links.map((link, index) => (
                  <tr key={index}>
                    <td>
                      <Link href={`/notes/${link.from.id}`}>{link.from.title}</Link>
                    </td>
                    <td>{RELATION_NAMES[link.rel] ?? link.rel}</td>
                    <td>
                      <Link href={`/notes/${link.to.id}`}>{link.to.title}</Link>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="atlas-empty">
              {notes.size ? "No note links to another note yet, so there is nothing to map." : "There are no notes yet, so there is nothing to map."}
            </p>
          )}
        </article>
      </div>
    </SiteFrame>
  );
}
