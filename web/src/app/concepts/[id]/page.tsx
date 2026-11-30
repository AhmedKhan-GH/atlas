import type { Metadata } from "next";
import { notFound } from "next/navigation";
import { StatusItem } from "@compass-ui";
import { OnThisPage } from "@/components/on-this-page";
import { SiteFrame } from "@/components/site-frame";
import { readAtlas } from "@/lib/content";
import { renderNoteBody } from "@/lib/markdown";

export const dynamic = "force-dynamic";

type Props = { params: Promise<{ id: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const { concepts } = readAtlas();
  return { title: concepts.get((await params).id)?.title ?? "Not found" };
}

export default async function ConceptPage({ params }: Props) {
  const { concepts } = readAtlas();
  const concept = concepts.get((await params).id);
  if (!concept) notFound();
  const { html, headings } = renderNoteBody(concept.body, { noteBase: "/concepts/" });
  const contents = headings.map((heading) => ({ id: heading.id, label: heading.text, depth: heading.depth - 1 }));
  return (
    <SiteFrame
      status={
        <>
          <StatusItem>Canonical concept</StatusItem>
          {concept.root && <StatusItem>Root</StatusItem>}
        </>
      }
    >
      <div className="atlas-page" data-contents="">
        <article className="atlas-main atlas-note">
          <h1 className="atlas-title">{concept.title}</h1>
          <p className="atlas-note-facts">
            <span className="atlas-note-type">Concept</span>
            {concept.root && <span className="atlas-tag">Root</span>}
          </p>
          <p className="atlas-note-summary">{concept.summary}</p>
          <div className="atlas-prose atlas-note-body" dangerouslySetInnerHTML={{ __html: html }} />
        </article>
        <aside className="atlas-aside">
          <OnThisPage entries={contents} />
        </aside>
      </div>
    </SiteFrame>
  );
}
