import type { Metadata } from "next";
import Link from "next/link";
import { AtlasCounts } from "@/components/counts";
import { SiteFrame } from "@/components/site-frame";
import { readAtlas, TYPES } from "@/lib/content";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "By type" };

export default function TypesPage() {
  const { volumes, notes } = readAtlas();
  const groups = TYPES.map((type) => ({
    type,
    notes: [...notes.values()].filter((note) => note.type === type).sort((a, b) => a.title.localeCompare(b.title)),
  })).filter((group) => group.notes.length);
  return (
    <SiteFrame status={<AtlasCounts volumes={volumes} notes={notes} />}>
      <div className="atlas-page">
        <article className="atlas-main">
          <h1 className="atlas-title">By type</h1>
          {groups.map((group) => (
            <section key={group.type}>
              <h2 className="atlas-heading">{`${group.type.charAt(0).toUpperCase()}${group.type.slice(1)}s`}</h2>
              <ul className="sb-list atlas-lessons">
                {group.notes.map((note) => (
                  <li key={note.id} className="atlas-lesson">
                    <Link href={`/notes/${note.id}`} className="atlas-lesson-title">
                      {note.title}
                    </Link>
                  </li>
                ))}
              </ul>
            </section>
          ))}
          {!groups.length && <p className="atlas-empty">There are no notes yet, so there are no types to list.</p>}
        </article>
      </div>
    </SiteFrame>
  );
}
