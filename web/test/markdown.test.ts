import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { test } from "node:test";
import { pandocSlug, parseAttributes } from "../src/lib/attributes.ts";
import { readAtlas } from "../src/lib/content.ts";
import { prepare, renderInline, renderNoteBody } from "../src/lib/markdown.ts";
import { countLabels, renderNote } from "../src/lib/notes.ts";
import { FIXTURE, REPOSITORY } from "./helpers.ts";

/** The text of the HTML, without tags and without KaTeX's MathML copy. */
function textOf(html: string): string {
  return html
    .replace(/<annotation[\s\S]*?<\/annotation>/g, "")
    .replace(/<math[\s\S]*?<\/math>/g, "")
    .replace(/<[^>]+>/g, "")
    .replace(/\s+/g, " ");
}

function renderFixture() {
  const { volumes, notes } = readAtlas(FIXTURE);
  return renderNote(notes.get("fixture-groups")!, notes, volumes);
}

test("numbers the fixture note's blocks by its section, each kind on its own count", () => {
  const { html, place } = renderFixture();
  assert.equal(place?.section.number, "1.2");
  const text = textOf(html);
  for (const label of [
    "Definition 1.2.1 (Group).",
    "Example 1.2.1.",
    "Definition 1.2.2 (Abelian group).",
    "Theorem 1.2.1.",
    "Exercise 1.2.1.",
    "Proof.",
    "(1.1)",
  ])
    assert.ok(text.includes(label), `missing ${label}`);
  assert.ok(html.includes('id="def-group" class="atlas-block atlas-definition"'));
  assert.ok(html.includes('id="exr-even" class="atlas-block atlas-exercise"'));
});

test("leaves the headings inside a note unnumbered and lists them beside it", () => {
  const { html, headings } = renderFixture();
  assert.deepEqual(headings, [
    { id: "examples", text: "Examples", depth: 2 },
    { id: "exercises", text: "Exercises", depth: 2 },
  ]);
  assert.ok(html.includes('<h2 id="examples">Examples</h2>'));
  // A block's title heading becomes its name, not a heading of the page.
  assert.ok(!html.includes(">Group</h2>"));
});

test("resolves cross-references, links to notes and @sec references to other notes", () => {
  const { html } = renderFixture();
  assert.ok(html.includes('<a href="#exm-integers" class="atlas-ref">Example 1.2.1</a>'));
  assert.ok(html.includes('<a href="#def-group" class="atlas-ref">1.2.1</a>'), "[-@def-group] gives the number alone");
  // Equations count through the chapter, as in the tomes: the first equation of Chapter 1 is (1.1).
  assert.ok(html.includes('<a href="#eq-associative" class="atlas-ref">Equation 1.1</a>'));
  assert.ok(html.includes('<a href="/notes/fixture-sets" class="atlas-ref">Section 1.1</a>'));
  assert.ok(html.includes('<a href="/notes/fixture-sets">set</a>'));
});

test("routes relative concept links to concept pages", () => {
  const { html } = renderNoteBody("See [set](set.qmd) and [coordinates](../concepts/coordinate-vector.qmd).", {
    noteBase: "/concepts/",
  });
  assert.ok(html.includes('<a href="/concepts/set">set</a>'));
  assert.ok(html.includes('<a href="/concepts/coordinate-vector">coordinates</a>'));
});

test("renders maths with KaTeX, lettered exercise parts and the end of a proof", () => {
  const { html } = renderFixture();
  assert.ok(html.includes('class="katex"'));
  assert.ok(html.includes('class="katex-display"'));
  assert.ok(!html.includes("$G$"), "no TeX is left unrendered");
  assert.ok(html.includes('<ol type="a" class="atlas-lettered atlas-lettered-paren">'));
  assert.ok(textOf(html).includes("Check that the sum of two even integers is even."));
  assert.ok(html.includes('<span class="atlas-qed">∎</span>'));
});

test("leaves code blocks alone", () => {
  const { html } = renderFixture();
  assert.ok(html.includes("<pre><code>::: {#def-not-a-block}\n:::\n</code></pre>"));
  assert.ok(!html.includes('id="def-not-a-block"'));
});

test("counts equations on from the chapter's earlier sections", () => {
  const { html } = renderNoteBody("$$\nx\n$$ {#eq-x}\n\nSee @eq-x.", { section: "1.3", chapter: "1", before: { eq: 2, fig: 0 } });
  assert.ok(textOf(html).includes("(1.3)"));
  assert.ok(html.includes(">Equation 1.3</a>"));
});

test("numbers a loose note from 1 and marks a reference it cannot resolve", () => {
  const { html } = renderNoteBody("::: {#exm-a}\nOne.\n:::\n\n::: {#exm-b}\nTwo, after @exm-a and @thm-missing.\n:::\n");
  const text = textOf(html);
  assert.ok(text.includes("Example 1. One."));
  assert.ok(text.includes("Example 2. Two, after Example 1 and ?@thm-missing."));
});

test("keeps citations and e-mail addresses out of the cross-references", () => {
  const html = renderInline("As [@stewart2021calculus] shows; write to someone@example.com.");
  assert.ok(/<span class="atlas-cite"[^>]*>\(Stewart, Clegg and Watson 2021\)<\/span>/.test(html), html);
  assert.ok(html.includes("someone@example.com"));
  assert.ok(!html.includes("atlas-ref"));
});

test("nests fenced divs and reads Pandoc attributes", () => {
  const { html } = renderNoteBody(":::: {#exr-outer}\nOuter.\n\n::: {.proof}\nInner.\n:::\n::::\n", { section: "2.1" });
  assert.match(textOf(html), /Exercise 2\.1\.1\. Outer\. Proof\. Inner\.∎/);
  assert.deepEqual(parseAttributes('{#def-x .unnumbered name="A \\"quoted\\" name" key=v}'), {
    id: "def-x",
    classes: ["unnumbered"],
    pairs: { name: 'A "quoted" name', key: "v" },
  });
});

test("gives headings Pandoc's identifiers", () => {
  assert.equal(pandocSlug("1. First designs and the tool flow"), "first-designs-and-the-tool-flow");
  assert.equal(pandocSlug("Vectors in Rⁿ"), "vectors-in-rⁿ");
  assert.equal(pandocSlug("2.4"), "section");
});

test("separates fence lines and moves an equation's label, outside code only", () => {
  assert.equal(prepare("::: {#def-a}\nText\n:::"), "\n::: {#def-a}\n\nText\n\n:::\n");
  assert.equal(prepare("$$\nx\n$$ {#eq-x}"), "$$\nx\n$$\n\n{#eq-x}\n");
  assert.equal(prepare("```\n:::\n```"), "```\n:::\n```");
});

// The fixture is in the format the Python side reads: `atlas check` passes on it. Skipped where uv is not installed.
const uv = spawnSync("uv", ["--version"]).status === 0;
test("the Python side accepts the fixture notes and book", { skip: !uv && "uv is not installed" }, () => {
  const run = spawnSync("uv", ["run", "--project", REPOSITORY, "atlas", "check"], { cwd: FIXTURE, encoding: "utf8" });
  assert.equal(run.status, 0, run.stderr + run.stdout);
  assert.match(run.stdout, /check: ok/);
});

test("cites from references.bib with a locator, and keeps an unknown key raw", () => {
  const known = renderInline("Defined in [@stewart2021calculus, p. 836].");
  assert.ok(known.includes("(Stewart, Clegg and Watson 2021, p. 836)"), known);
  const unknown = renderInline("See [@nobody1999missing, p. 3].");
  assert.ok(unknown.includes("[nobody1999missing, p. 3]"), unknown);
});

test("numbers a captioned table by chapter and lets the text refer to it", () => {
  const { html } = renderNoteBody("See @tbl-laws.\n\n| a | b |\n|--|--|\n| 1 | 2 |\n\n: The laws {#tbl-laws .nowrap}\n", { chapter: "19", section: "19.1" });
  const text = textOf(html);
  assert.ok(text.includes("See Table 19.1."), text);
  assert.ok(text.includes("Table 19.1. The laws"), text);
  assert.ok(/<figure[^>]*id="tbl-laws"[^>]*class="[^"]*atlas-table[^"]*nowrap/.test(html) || /<figure[^>]*class="[^"]*atlas-table[^"]*nowrap[^"]*"[^>]*id="tbl-laws"/.test(html), html);
});


test("numbers every display equation and counts unlabeled displays in earlier sections", () => {
  const source = "$$\nx\n$$\n\n$$\ny\n$$ {#eq-y}\n\nSee @eq-y.";
  const { html } = renderNoteBody(source, { chapter: "1" });
  const text = textOf(html);
  assert.ok(text.includes("(1.1)"));
  assert.ok(text.includes("(1.2)"));
  assert.ok(html.includes('id="eq-display-1-1"'));
  assert.ok(html.includes('<a href="#eq-y" class="atlas-ref">Equation 1.2</a>'));
  assert.deepEqual(countLabels(source), { eq: 2, fig: 0, tbl: 0 });
});
