import type { Metadata } from "next";
import Link from "next/link";
import { StatusItem } from "@compass-ui";
import { SiteFrame } from "@/components/site-frame";
import { plural, readAtlas } from "@/lib/content";

export const dynamic = "force-dynamic";
export const metadata: Metadata = { title: "Concepts" };

export default function ConceptsPage() {
  const { concepts } = readAtlas();
  const sorted = [...concepts.values()].sort((a, b) => a.title.localeCompare(b.title));
  return (
    <SiteFrame status={<StatusItem>{plural(concepts.size, "concept")}</StatusItem>}>
      <div className="atlas-page">
        <article className="atlas-main">
          <h1 className="atlas-title">Concepts</h1>
          <p>
            Canonical definitions and explanations. Books link to these pages instead of reintroducing concepts.{" "}
            <Link href="/concepts/map">Explore the concept map</Link>.
          </p>
          {sorted.length ? (
            <table className="sb-table atlas-table">
              <thead>
                <tr>
                  <th scope="col">Concept</th>
                  <th scope="col">Summary</th>
                </tr>
              </thead>
              <tbody>
                {sorted.map((concept) => (
                  <tr key={concept.id}>
                    <td>
                      <Link href={`/concepts/${concept.id}`}>{concept.title}</Link>
                    </td>
                    <td>{concept.summary}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          ) : (
            <p className="atlas-empty">There are no canonical concept pages yet.</p>
          )}
        </article>
      </div>
    </SiteFrame>
  );
}
