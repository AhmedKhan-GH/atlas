import assert from "node:assert/strict";
import { test } from "node:test";
import { bookView, shelfViews } from "../src/lib/books.ts";
import { findVolume, loadVolumes, readAtlas, readShelves, shelvesPath } from "../src/lib/content.ts";
import { FIXTURE, REPOSITORY } from "./helpers.ts";

test("lists a book's parts flush and its chapters beneath them on the contents", () => {
  const volume = findVolume(REPOSITORY, "verilog-systemverilog")!;
  const book = bookView(volume, new Map());
  assert.equal(book.contents[0]?.label, "Sources");
  assert.deepEqual(
    book.contents.filter((entry) => entry.depth === 1).map((entry) => entry.id),
    ["sources", "part-i", "part-ii", "part-iii", "part-iv"],
  );
  assert.equal(book.contents.filter((entry) => entry.depth === 2).length, 17);
  assert.deepEqual(book.contents[2], { id: "first-designs-and-the-tool-flow", label: "1. First designs and the tool flow", depth: 2 });
  assert.equal(book.numberWidth, 5);
});

test("shows V and SV badges only in books that ask for them, and SV alone for SystemVerilog sections", () => {
  const verilog = bookView(findVolume(REPOSITORY, "verilog-systemverilog")!, new Map());
  const lessons = verilog.parts.flatMap((part) => part.chapters.flatMap((chapter) => chapter.lessons));
  assert.deepEqual(lessons.find((lesson) => lesson.number === "1.1")?.languages, ["V", "SV"]);
  assert.deepEqual(lessons.find((lesson) => lesson.number === "2.4")?.languages, ["SV"]);
  assert.deepEqual(lessons.find((lesson) => lesson.number === "13.1")?.languages, ["SV"]);
  assert.ok(lessons.every((lesson) => lesson.planned && lesson.href === null));
  const maths = bookView(findVolume(REPOSITORY, "arithmetic-to-tensors")!, new Map());
  assert.ok(maths.parts.every((part) => part.chapters.every((chapter) => chapter.lessons.every((lesson) => !lesson.languages.length))));
});

test("links a written section to its note and keeps the planned mark for the rest", () => {
  const { volumes, notes } = readAtlas(FIXTURE);
  const lessons = bookView(volumes[0]!, notes).parts[0]!.chapters[0]!.lessons;
  assert.deepEqual(
    lessons.map((lesson) => [lesson.number, lesson.href, lesson.planned]),
    [
      ["1.1", "/notes/fixture-sets", false],
      ["1.2", "/notes/fixture-groups", false],
      ["1.3", null, true],
    ],
  );
});

test("puts each book on its shelf with its size and progress", () => {
  const volumes = loadVolumes(REPOSITORY);
  const shelves = shelfViews(readShelves(shelvesPath(REPOSITORY)), volumes, new Map());
  assert.deepEqual(
    shelves.map((shelf) => shelf.books.map((book) => [book.title, book.size, book.written, book.total])),
    [
      [["Digital Design with Verilog and SystemVerilog", "17 chapters · 134 sections", 0, 134]],
      [["Algebra from Arithmetic to Tensors", "60 chapters · 286 sections", 0, 286]],
    ],
  );
  const fixture = readAtlas(FIXTURE);
  const row = shelfViews(fixture.shelves, fixture.volumes, fixture.notes)[0]!.books[0]!;
  assert.equal(row.description, "A book for the tests. It has *one* part.");
  assert.equal(row.written, 2);
});
