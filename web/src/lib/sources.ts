export type SourceEntry = { code: string; reference: string };
export type SourceGroup<T extends { code: string }> = { letter: string; entries: T[] };

/** A source list longer than this is grouped by the first letter of its codes. */
export const GROUPING_THRESHOLD = 40;

/** The groups of a long source list, A to Z, each sorted by code; null when the list is short enough to show flat. */
export function groupSources<T extends { code: string }>(sources: T[]): SourceGroup<T>[] | null {
  if (sources.length <= GROUPING_THRESHOLD) return null;
  const byLetter = new Map<string, T[]>();
  for (const source of sources) {
    const letter = source.code.charAt(0).toUpperCase();
    byLetter.set(letter, [...(byLetter.get(letter) ?? []), source]);
  }
  return [...byLetter.entries()]
    .sort(([a], [b]) => (a < b ? -1 : a > b ? 1 : 0))
    .map(([letter, entries]) => ({ letter, entries: entries.sort((a, b) => (a.code < b.code ? -1 : a.code > b.code ? 1 : 0)) }));
}

/** The anchor id of a source entry. */
export function sourceAnchor(code: string): string {
  return `source-${code}`;
}
