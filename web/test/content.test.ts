import assert from "node:assert/strict";
import path from "node:path";
import { test } from "node:test";
import {
  chapterCount,
  defaultDescription,
  findVolume,
  loadVolumes,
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
  assert.deepEqual(
    volumes.map((volume) => volume.name),
    ["arithmetic-to-tensors", "verilog-systemverilog"],
  );
  const verilog = findVolume(REPOSITORY, "verilog-systemverilog")!;
  assert.equal(verilog.languages, true);
  assert.equal(chapterCount(verilog), 17);
  assert.equal(sections(verilog).length, 134);
  assert.equal(sizeLabel(verilog), "17 chapters · 134 sections");
  assert.ok(sections(verilog).every((section) => section.status === "planned"));
  const maths = findVolume(REPOSITORY, "arithmetic-to-tensors")!;
  assert.equal(maths.languages, false);
  assert.equal(sizeLabel(maths), "60 chapters · 286 sections");
  assert.equal(maths.parts[0]?.purpose, "calculate exactly and estimate reliably with numbers, quantities and units.");
  const shelves = readShelves(shelvesPath(REPOSITORY));
  assert.deepEqual(
    shelves.map((shelf) => [shelf.title, shelf.books.map((book) => book.name)]),
    [
      ["Hardware", ["verilog-systemverilog"]],
      ["Mathematics", ["arithmetic-to-tensors"]],
    ],
  );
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

test("rejects a note without a header, as atlas check does", () => {
  assert.throws(() => parseNote("no header here", path.join(FIXTURE, "notes/x.qmd")), SourceError);
  const note = parseNote("---\nid: x\ntitle: X\ntype: concept\n---\nBody\n", "x.qmd");
  assert.equal(note.status, "draft");
  assert.equal(note.body, "Body\n");
});
