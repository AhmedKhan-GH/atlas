import type { Metadata } from "next";
import Link from "next/link";
import { StatusItem } from "@compass-ui";
import { ConceptMap } from "@/components/concept-map";
import { SiteFrame } from "@/components/site-frame";
import { buildConceptGraph } from "@/lib/concept-map";
import { plural, readAtlas } from "@/lib/content";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Concept Map" };

export default function ConceptMapPage() {
  const { concepts, volumes } = readAtlas();
  const graph = buildConceptGraph(concepts, volumes);
  const sectionCount = graph.nodes.filter((node) => node.kind === "section").length;
  return (
    <SiteFrame
      status={
        <>
          <StatusItem>{plural(concepts.size, "concept")}</StatusItem>
          <StatusItem>{plural(sectionCount, "book section")}</StatusItem>
        </>
      }
    >
      <div className="atlas-page atlas-map-page">
        <main className="atlas-main">
          <Link href="/concepts" className="atlas-map-back">Concepts</Link>
          <h1 className="atlas-title">Concept Map</h1>
          <p className="atlas-intro">
            Canonical concepts, their prerequisites and relationships, and the book sections that treat them.
          </p>
          <ConceptMap graph={graph} />
        </main>
      </div>
    </SiteFrame>
  );
}
