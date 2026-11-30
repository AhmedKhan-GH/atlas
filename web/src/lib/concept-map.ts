import type { Concept, TreatmentRole, Volume } from "./content.ts";

export type ConceptEdgeKind = "depends-on" | "related" | "broader";
export type GraphEdgeKind = ConceptEdgeKind | TreatmentRole;

export type GraphNode = {
  id: string;
  kind: "concept" | "section";
  title: string;
  summary: string;
  href: string;
  root: boolean;
  dependentCount: number;
  radius: number;
  conceptId?: string;
  sectionId?: string;
  book?: string;
  number?: string;
};

export type GraphEdge = {
  id: string;
  source: string;
  target: string;
  kind: GraphEdgeKind;
};

export type ConceptGraph = { nodes: GraphNode[]; edges: GraphEdge[] };

export function conceptNodeId(id: string): string {
  return `concept:${id}`;
}

function sectionNodeId(volume: string, id: string): string {
  return `section:${volume}:${id}`;
}

export function buildConceptGraph(concepts: ReadonlyMap<string, Concept>, volumes: Volume[]): ConceptGraph {
  const ordered = [...concepts.values()].sort((a, b) => a.title.localeCompare(b.title));
  const dependentCounts = new Map<string, number>();
  for (const concept of ordered)
    for (const target of new Set(concept.dependsOn))
      if (concepts.has(target)) dependentCounts.set(target, (dependentCounts.get(target) ?? 0) + 1);

  const nodes: GraphNode[] = ordered.map((concept) => {
    const dependentCount = dependentCounts.get(concept.id) ?? 0;
    return {
      id: conceptNodeId(concept.id),
      kind: "concept",
      conceptId: concept.id,
      title: concept.title,
      summary: concept.summary,
      href: `/concepts/${encodeURIComponent(concept.id)}`,
      root: concept.root,
      dependentCount,
      radius: 11 + Math.min(10, Math.sqrt(dependentCount) * 3),
    };
  });
  const edges: GraphEdge[] = [];
  const edgeIds = new Set<string>();
  const addEdge = (source: string, target: string, kind: GraphEdgeKind) => {
    const endpoints = kind === "related" ? [source, target].sort() : [source, target];
    const id = `${kind}:${endpoints[0]}:${endpoints[1]}`;
    if (edgeIds.has(id)) return;
    edgeIds.add(id);
    edges.push({ id, source, target, kind });
  };

  for (const concept of ordered) {
    for (const target of new Set(concept.dependsOn))
      if (concepts.has(target)) addEdge(conceptNodeId(concept.id), conceptNodeId(target), "depends-on");
    for (const target of new Set(concept.related))
      if (concepts.has(target)) addEdge(conceptNodeId(concept.id), conceptNodeId(target), "related");
    if (concept.broader && concepts.has(concept.broader))
      addEdge(conceptNodeId(concept.id), conceptNodeId(concept.broader), "broader");
  }

  for (const volume of volumes)
    for (const chapter of [...volume.chapters, ...volume.parts.flatMap((part) => part.chapters)])
      for (const section of chapter.sections) {
        const treatments = section.concepts.filter((treatment) => concepts.has(treatment.id));
        if (!treatments.length) continue;
        const source = sectionNodeId(volume.name, section.id);
        nodes.push({
          id: source,
          kind: "section",
          sectionId: section.id,
          book: volume.name,
          number: section.number,
          title: section.title,
          summary: [volume.title, chapter.title, section.summary].filter(Boolean).join(" · "),
          href: `/books/${encodeURIComponent(volume.name)}#${encodeURIComponent(section.id)}`,
          root: false,
          dependentCount: 0,
          radius: 8,
        });
        for (const treatment of treatments) addEdge(source, conceptNodeId(treatment.id), treatment.role);
      }

  return { nodes, edges };
}

export function graphHighlight(graph: ConceptGraph, activeId: string | null): { nodes: Set<string>; edges: Set<string> } {
  const nodes = new Set<string>();
  const edges = new Set<string>();
  const active = graph.nodes.find((node) => node.id === activeId);
  if (!active) return { nodes, edges };

  nodes.add(active.id);
  if (active.kind === "section") {
    for (const edge of graph.edges)
      if (edge.source === active.id) {
        nodes.add(edge.target);
        edges.add(edge.id);
      }
    return { nodes, edges };
  }

  const visit = (start: string, direction: "prerequisites" | "dependents") => {
    const pending = [start];
    const visited = new Set<string>();
    while (pending.length) {
      const current = pending.pop()!;
      if (visited.has(current)) continue;
      visited.add(current);
      nodes.add(current);
      for (const edge of graph.edges) {
        if (edge.kind !== "depends-on") continue;
        const matches = direction === "prerequisites" ? edge.source === current : edge.target === current;
        if (matches) pending.push(direction === "prerequisites" ? edge.target : edge.source);
      }
    }
  };
  visit(active.id, "prerequisites");
  visit(active.id, "dependents");

  for (const edge of graph.edges) {
    if (edge.kind === "depends-on" && nodes.has(edge.source) && nodes.has(edge.target)) edges.add(edge.id);
    if (edge.source.startsWith("section:") && nodes.has(edge.target)) {
      edges.add(edge.id);
      nodes.add(edge.source);
    }
  }
  return { nodes, edges };
}
