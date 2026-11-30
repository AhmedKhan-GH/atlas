import assert from "node:assert/strict";
import { test } from "node:test";
import { readAtlas, TREATMENT_ROLES, type Volume } from "../src/lib/content.ts";
import { buildConceptGraph, conceptNodeId, graphHighlight } from "../src/lib/concept-map.ts";
import { FIXTURE, REPOSITORY } from "./helpers.ts";

test("builds concept and section nodes with typed edges from fixture metadata", () => {
  const { concepts, volumes } = readAtlas(FIXTURE);
  const graph = buildConceptGraph(concepts, volumes);
  assert.equal(graph.nodes.filter((node) => node.kind === "concept").length, 3);
  assert.equal(graph.nodes.filter((node) => node.kind === "section").length, 3);
  assert.equal(graph.edges.length, 11);
  assert.deepEqual(
    graph.edges.filter((edge) => edge.kind === "depends-on").map((edge) => [edge.source, edge.target]),
    [
      [conceptNodeId("fixture-function"), conceptNodeId("fixture-set")],
      [conceptNodeId("fixture-group"), conceptNodeId("fixture-set")],
      [conceptNodeId("fixture-group"), conceptNodeId("fixture-function")],
    ],
  );
  assert.equal(graph.edges.filter((edge) => edge.kind === "related").length, 1);
  assert.equal(graph.edges.filter((edge) => edge.kind === "broader").length, 1);
  assert.deepEqual(
    TREATMENT_ROLES.map((role) => graph.edges.filter((edge) => edge.kind === role).length),
    [1, 1, 1, 2, 1],
  );

  const root = graph.nodes.find((node) => node.id === conceptNodeId("fixture-set"))!;
  const group = graph.nodes.find((node) => node.id === conceptNodeId("fixture-group"))!;
  assert.equal(root.root, true);
  assert.equal(root.dependentCount, 2);
  assert.equal(group.dependentCount, 0);
  assert.ok(root.radius > group.radius);
  const section = graph.nodes.find((node) => node.sectionId === "fixture-groups");
  assert.equal(section?.href, "/books/fixture-algebra#fixture-groups");
  assert.equal(section?.number, "1.2");
});

test("keeps the concept layer when no volume sections declare treatments", () => {
  const { concepts, volumes } = readAtlas(FIXTURE);
  const withoutDeclarations: Volume[] = volumes.map((volume) => ({
    ...volume,
    chapters: volume.chapters.map((chapter) => ({
      ...chapter,
      sections: chapter.sections.map((section) => ({ ...section, concepts: [] })),
    })),
    parts: volume.parts.map((part) => ({
      ...part,
      chapters: part.chapters.map((chapter) => ({
        ...chapter,
        sections: chapter.sections.map((section) => ({ ...section, concepts: [] })),
      })),
    })),
  }));
  const graph = buildConceptGraph(concepts, withoutDeclarations);
  assert.equal(graph.nodes.length, 3);
  assert.ok(graph.nodes.every((node) => node.kind === "concept"));
  assert.equal(graph.edges.length, 5);
  assert.ok(graph.edges.every((edge) => ["depends-on", "related", "broader"].includes(edge.kind)));
});

test("highlights all prerequisites, dependents and their section treatments", () => {
  const { concepts, volumes } = readAtlas(FIXTURE);
  const graph = buildConceptGraph(concepts, volumes);
  const highlight = graphHighlight(graph, conceptNodeId("fixture-function"));
  assert.ok(highlight.nodes.has(conceptNodeId("fixture-set")));
  assert.ok(highlight.nodes.has(conceptNodeId("fixture-function")));
  assert.ok(highlight.nodes.has(conceptNodeId("fixture-group")));
  assert.equal(highlight.nodes.size, 6);
  assert.equal(highlight.edges.size, 9);
});

test("links the interpretability opening section to coordinate vectors", () => {
  const { concepts, volumes } = readAtlas(REPOSITORY);
  const graph = buildConceptGraph(concepts, volumes);
  const section = graph.nodes.find((node) => node.sectionId === "ai-tokens-embeddings-and-the-unembedding");
  assert.ok(section);
  assert.equal(section.book, "interpretability-and-alignment");
  const edge = graph.edges.find(
    (candidate) => candidate.source === section.id && candidate.target === conceptNodeId("coordinate-vector"),
  );
  assert.equal(edge?.kind, "introduces");
});
