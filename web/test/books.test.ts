import assert from "node:assert/strict";
import { test } from "node:test";
import { bookView, shelfViews } from "../src/lib/books.ts";
import { chapterCount, findVolume, loadVolumes, readAtlas, readShelves, shelvesPath } from "../src/lib/content.ts";
import { FIXTURE, REPOSITORY } from "./helpers.ts";

test("lists a book's parts flush and its chapters beneath them on the contents", () => {
  const volume = findVolume(REPOSITORY, "verilog-systemverilog")!;
  const book = bookView(volume, new Map());
  assert.equal(book.contents[0]?.label, "Sources");
  const parts = book.contents.filter((entry) => entry.depth === 1);
  assert.equal(parts[0]?.id, "sources");
  assert.equal(parts.length, 1 + book.parts.length);
  assert.equal(book.contents.filter((entry) => entry.depth === 2).length, chapterCount(volume));
  assert.match(book.contents[2]?.label ?? "", /^1\. /);
});

test("shows V and SV badges only in books that ask for them, and SV alone for SystemVerilog sections", () => {
  const verilog = bookView(findVolume(REPOSITORY, "verilog-systemverilog")!, new Map());
  const lessons = verilog.parts.flatMap((part) => part.chapters.flatMap((chapter) => chapter.lessons));
  assert.ok(lessons.length > 0);
  assert.ok(lessons.every((lesson) => lesson.languages.length > 0 && lesson.languages.every((name) => name === "V" || name === "SV")));
  assert.ok(lessons.some((lesson) => lesson.languages.length === 1 && lesson.languages[0] === "SV"));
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
  const declared = readShelves(shelvesPath(REPOSITORY));
  const shelves = shelfViews(declared, volumes, new Map());
  assert.equal(shelves.length, declared.length);
  for (const shelf of shelves)
    for (const book of shelf.books) {
      assert.match(book.size, /^\d+ chapters · \d+ sections$/);
      assert.ok(book.written >= 0 && book.written <= book.total);
      assert.ok(book.cover !== null, `expected cover for ${book.name}`);
      assert.ok(book.cover.shortTitle.length > 0);
      assert.match(book.cover.subtitle, /^from /);
    }
  const fixture = readAtlas(FIXTURE);
  const row = shelfViews(fixture.shelves, fixture.volumes, fixture.notes)[0]!.books[0]!;
  assert.equal(row.description, "A book for the tests. It has *one* part.");
  assert.equal(row.written, 2);
});
