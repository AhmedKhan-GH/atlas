import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { Label, StatusItem } from "@compass-ui";
import { OnThisPage } from "@/components/on-this-page";
import { SiteFrame } from "@/components/site-frame";
import { readAtlas } from "@/lib/content";
import { backlinks, connections, renderNote } from "@/lib/notes";

export const dynamic = "force-dynamic";

type Props = { params: Promise<{ id: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { notes } = readAtlas();
  return { title: notes.get((await params).id)?.title ?? "Not found" };
}

export default async function NotePage({ params }: Props) {
  const { volumes, notes } = readAtlas();
  const note = notes.get((await params).id);
  if (!note) notFound();
  const { html, headings, place } = renderNote(note, notes, volumes);
  const linked = connections(note, notes, backlinks(notes).get(note.id) ?? []);
  const contents = headings.map((heading) => ({ id: heading.id, label: heading.text, depth: heading.depth - 1 }));
  if (linked.length) contents.push({ id: "connections", label: "Connections", depth: 1 });
  return (
    <SiteFrame
      status={
        <>
          <StatusItem>{note.type}</StatusItem>
          <StatusItem>{note.status}</StatusItem>
        </>
      }
    >
      <div className="atlas-page" data-contents="">
        <article className="atlas-main atlas-note">
          {place && (
            <p className="atlas-note-place">
              <Link href={`/books/${place.volume.name}#${note.id}`}>{place.volume.title}</Link>
              {place.section.number && <span>, Section {place.section.number}</span>}
            </p>
          )}
          <h1 className="atlas-title">{note.title}</h1>
          <p className="atlas-note-facts">
            <span className="atlas-note-type">{note.type}</span>
            {note.tags.map((tag) => (
              <span key={tag} className="atlas-tag">
                {tag}
              </span>
            ))}
            {note.created && <span className="atlas-mono">{note.created}</span>}
          </p>
          {place?.section.summary && <p className="atlas-note-summary">{place.section.summary}</p>}
          <div className="atlas-prose atlas-note-body" dangerouslySetInnerHTML={{ __html: html }} />
          {linked.length > 0 && (
            <section className="atlas-connections">
              <h2 id="connections" className="atlas-heading">
                Connections
              </h2>
              <dl>
                {linked.map((connection) => (
                  <div key={connection.label} className="atlas-connection">
                    <dt>
                      <Label>{connection.label}</Label>
                    </dt>
                    <dd>
                      {connection.notes.map((target, index) => (
                        <span key={target.id}>
                          {index > 0 && ", "}
                          <Link href={`/notes/${target.id}`}>{target.title}</Link>
                        </span>
                      ))}
                    </dd>
                  </div>
                ))}
              </dl>
            </section>
          )}
        </article>
        <aside className="atlas-aside">
          <OnThisPage entries={contents} />
        </aside>
      </div>
    </SiteFrame>
  );
}
