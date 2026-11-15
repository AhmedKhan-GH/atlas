"use client";
import { useEffect } from "react";
import type { SourceGroup } from "@/lib/sources";

export type SourceRow = { code: string; html: string; anchor: string };

/** Opens the group holding the entry named by the address, and scrolls to the entry. */
function openTarget() {
  const id = decodeURIComponent(window.location.hash.slice(1));
  if (!id) return;
  const target = document.getElementById(id);
  const group = target?.closest("details");
  if (!target || !group) return;
  group.open = true;
  target.scrollIntoView();
}

/** A long source list as one closed group per letter. */
export function SourceGroups({ groups }: { groups: SourceGroup<SourceRow>[] }) {
  useEffect(() => {
    openTarget();
    window.addEventListener("hashchange", openTarget);
    return () => window.removeEventListener("hashchange", openTarget);
  }, []);
  return (
    <div className="atlas-source-groups">
      {groups.map((group) => (
        <details key={group.letter} className="atlas-source-group">
          <summary>
            {group.letter} · {group.entries.length}
          </summary>
          <table className="atlas-sources">
            <tbody>
              {group.entries.map((source) => (
                <tr key={source.code} id={source.anchor}>
                  <td className="atlas-source-code">{source.code}</td>
                  <td dangerouslySetInnerHTML={{ __html: source.html }} />
                </tr>
              ))}
            </tbody>
          </table>
        </details>
      ))}
    </div>
  );
}
