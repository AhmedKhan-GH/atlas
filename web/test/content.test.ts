import assert from "node:assert/strict";
import fs from "node:fs";
import path from "node:path";
import { test } from "node:test";
import {
  chapterCount,
  defaultDescription,
  findVolume,
  loadConcepts,
  loadVolumes,
  parseConcept,
  parseNote,
  readAtlas,
  readShelves,
  sections,
  shelvesPath,
  sizeLabel,
  SourceError,
  writtenSections,
} from "../src/lib/content.ts";
import { FIXTURE, REPOSITORY } from "./helpers.ts";

test("reads the repository's books as the Python package does", () => {
  const volumes = loadVolumes(REPOSITORY);
  const onDisk = fs
    .readdirSync(path.join(REPOSITORY, "volumes"))
    .filter((name) => name.endsWith(".yml") && name !== "shelves.yml")
    .map((name) => name.replace(/\.yml$/, ""))
    .sort();
  assert.deepEqual(volumes.map((volume) => volume.name), onDisk);
  const verilog = findVolume(REPOSITORY, "verilog-systemverilog")!;
  assert.equal(verilog.languages, true);
  assert.equal(sizeLabel(verilog), `${chapterCount(verilog)} chapters · ${sections(verilog).length} sections`);
  const maths = findVolume(REPOSITORY, "arithmetic-to-tensors")!;
  assert.equal(maths.languages, false);
  assert.ok(maths.parts.every((part) => part.purpose));
  assert.ok(writtenSections(maths, new Map()) <= sections(maths).length);
  const shelves = readShelves(shelvesPath(REPOSITORY));
  const shelved = shelves.flatMap((shelf) => shelf.books.map((book) => book.name)).sort();
  assert.deepEqual(shelved, onDisk);
});

test("finds only volumes, never the shelves file or a path outside volumes/", () => {
  assert.equal(findVolume(REPOSITORY, "shelves"), null);
  assert.equal(findVolume(REPOSITORY, "../pyproject"), null);
  assert.equal(findVolume(REPOSITORY, "no-such-book"), null);
});

test("reads a fixture Atlas with notes and counts what is written", () => {
  const { volumes, notes, shelves } = readAtlas(FIXTURE);
  assert.deepEqual([...notes.keys()], ["fixture-groups", "fixture-sets"]);
  const book = volumes[0]!;
  assert.equal(writtenSections(book, notes), 2);
  assert.equal(sections(book).length, 3);
  assert.equal(defaultDescription(book), "A book for the tests. It has *one* part.");
  assert.equal(shelves[0]?.books[0]?.description, "");
  const groups = notes.get("fixture-groups")!;
  assert.deepEqual(groups.links, [{ to: "fixture-sets", rel: "depends-on" }]);
  assert.equal(groups.created, "2026-11-14");
  assert.deepEqual(groups.tags, ["algebra", "structures"]);
});

test("reads canonical concept metadata from the repository", () => {
  const concepts = loadConcepts(REPOSITORY);
  assert.equal(concepts.size, 10);
  assert.equal(concepts.get("set")?.root, true);
  assert.deepEqual(concepts.get("field")?.dependsOn, ["set", "function"]);
  assert.deepEqual(concepts.get("field")?.related, ["rational", "integer"]);
  const parsed = parseConcept(
    "---\nid: sample\ntitle: Sample\nsummary: A sample.\ndepends_on: [set]\nrelated: []\nbroader: set\nroot: false\n---\nBody\n",
    "sample.qmd",
  );
  assert.equal(parsed.broader, "set");
  assert.equal(parsed.body, "Body\n");
});

test("rejects a note without a header, as atlas check does", () => {
  assert.throws(() => parseNote("no header here", path.join(FIXTURE, "notes/x.qmd")), SourceError);
  const note = parseNote("---\nid: x\ntitle: X\ntype: concept\n---\nBody\n", "x.qmd");
  assert.equal(note.status, "draft");
  assert.equal(note.body, "Body\n");
});
