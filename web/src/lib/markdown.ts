/**
 * Markdown to HTML for the site: the volumes' prefaces and references, and the notes. Notes are Quarto Markdown,
 * the same files `atlas check` and `atlas tome` read, so this understands the parts of Pandoc's syntax that notes use:
 * fenced divs (`::: {#def-group}`), numbered blocks, attributes on headings, equations and figures, cross-references
 * (`@def-group`), lettered lists for the parts of an exercise, and LaTeX maths, which KaTeX renders.
 *
 * Numbering follows atlas/text.py and latex/preamble.tex: blocks are numbered by section, as in Knuth. In
 * Section 1.2 the first definition is Definition 1.2.1 and the first example Example 1.2.1; each kind keeps its own
 * count. Headings inside a note are signposts and carry no number.
 */
import { authorList, bibliography } from "./bibliography";
import type {
  Blockquote,
  Heading,
  Image,
  Link,
  List,
  Nodes,
  Paragraph,
  Parent,
  PhrasingContent,
  Root,
  RootContent,
  Text,
} from "mdast";
import rehypeKatex from "rehype-katex";
import rehypeStringify from "rehype-stringify";
import remarkGfm from "remark-gfm";
import remarkMath from "remark-math";
import remarkParse from "remark-parse";
import remarkRehype from "remark-rehype";
import { unified } from "unified";
import type { VFile } from "vfile";
import { parseAttributes, slugger, type Attributes } from "./attributes.ts";

/** The numbered blocks, by the prefix of their id, as Quarto names them. */
export const BLOCK_KINDS: Record<string, { name: string; className: string }> = {
  def: { name: "Definition", className: "definition" },
  thm: { name: "Theorem", className: "theorem" },
  lem: { name: "Lemma", className: "lemma" },
  cor: { name: "Corollary", className: "corollary" },
  prp: { name: "Proposition", className: "proposition" },
  cnj: { name: "Conjecture", className: "conjecture" },
  exm: { name: "Example", className: "example" },
  exr: { name: "Exercise", className: "exercise" },
  sol: { name: "Solution", className: "solution" },
  rem: { name: "Remark", className: "remark" },
};

/** Blocks without a number, by class: `::: {.proof}`. A proof ends with a filled square, as in the tomes. */
export const UNNUMBERED_KINDS: Record<string, string> = { proof: "Proof", remark: "Remark", solution: "Solution" };

const CROSS_REFERENCE_PREFIXES = new Set([...Object.keys(BLOCK_KINDS), "eq", "fig", "tbl", "sec"]);

export type Reference = { label: string; number: string; href: string };

export type NoteContext = {
  /** The note's section number in its book ("1.2"), which prefixes every block number. Empty for a loose note. */
  section?: string;
  /**
   * The note's chapter number ("1"), which prefixes equation and figure numbers: the tomes number those by chapter,
   * so the first equation of Chapter 1 is (1.1) wherever it falls. Empty for a loose note.
   */
  chapter?: string;
  /** Equations and figures in the chapter's earlier sections, so the count goes on from them. */
  before?: { eq: number; fig: number; tbl?: number };
  /** References outside the note, for `@sec-<note id>`. */
  external?: (id: string) => Reference | undefined;
  /** The site route for relative .qmd links. */
  noteBase?: string;
};

export type HeadingEntry = { id: string; text: string; depth: number };

export type Rendered = { html: string; headings: HeadingEntry[]; references: Map<string, Reference> };

declare module "mdast" {
  interface Data {
    /** A fenced div, before it is given its number and head. */
    atlasDiv?: Attributes;
    /** A list whose markers were letters: "paren" for (a), "period" for a. and "bracket" for a). */
    atlasLettered?: string;
  }
}

const FENCE_OPEN = /^\s*:{3,}\s*(?:(\{[^}]*\})|([A-Za-z][\w-]*))\s*:*\s*$/;
const FENCE_CLOSE = /^\s*:{3,}\s*$/;
const CODE_FENCE = /^\s{0,3}(`{3,}|~{3,})/;
const EQUATION_CLOSE = /^(\s*)\$\$\s*(\{#eq-[^}]*\})\s*$/;
const LETTERED = /^(\s*)(\(([a-z])\)|([a-z])([.)]))(\s+)(?=\S)/;
const LETTERED_MARK = /^<!-- atlas:lettered (paren|period|bracket) -->$/;
const TRAILING_ATTRIBUTES = /\s*\{([^{}]*)\}\s*$/;
const ATTRIBUTES_ONLY = /^\s*\{([^{}]*)\}\s*$/;
/** A Quarto table caption on the line after a table: `: Caption {#tbl-id .class}`. */
const TABLE_CAPTION = /^:\s+([\s\S]*?)\s*\{([^{}]*)\}\s*$/;

/** The caption's inline content without the leading ": " and the trailing `{...}`. */
function captionInline(paragraph: Paragraph): PhrasingContent[] {
  const parts = structuredClone(paragraph.children) as PhrasingContent[];
  const first = parts[0];
  if (first?.type === "text") first.value = first.value.replace(/^:\s+/, "");
  const last = parts.at(-1);
  if (last?.type === "text") last.value = last.value.replace(/\s*\{[^{}]*\}\s*$/, "");
  return parts.filter((part) => part.type !== "text" || part.value !== "");
}

/**
 * Rewrites the source so CommonMark sees Pandoc's constructs: every fence line of a div stands alone between blank
 * lines, an equation's label moves to its own line after the closing $$, and lettered list markers become numbered
 * ones behind a mark. Lines inside code blocks are left alone.
 */
export function prepare(source: string): string {
  const out: string[] = [];
  let code: string | null = null;
  const expected = new Map<number, string>();
  let blank = false;
  for (const line of source.split("\n")) {
    const wasBlank = blank;
    blank = !line.trim();
    const fence = CODE_FENCE.exec(line);
    if (code !== null) {
      if (fence && fence[1]?.[0] === code[0] && (fence[1]?.length ?? 0) >= code.length && !line.trim().slice(fence[1]!.length))
        code = null;
      out.push(line);
      continue;
    }
    if (fence) {
      code = fence[1] ?? "```";
      out.push(line);
      continue;
    }
    if (FENCE_OPEN.test(line) || FENCE_CLOSE.test(line)) {
      out.push("", line.trim(), "");
      continue;
    }
    const equation = EQUATION_CLOSE.exec(line);
    if (equation) {
      out.push(`${equation[1]}$$`, "", `${equation[1]}${equation[2]}`, "");
      continue;
    }
    const lettered = LETTERED.exec(line);
    if (lettered) {
      const indent = lettered[1]?.length ?? 0;
      const letter = lettered[3] ?? lettered[4] ?? "";
      const next = letter === "a" ? "a" : expected.get(indent);
      if (letter === next) {
        const marker = lettered[2] ?? "";
        const delimiter = lettered[5] === ")" ? ")" : ".";
        const width = marker.length + (lettered[6]?.length ?? 1);
        const style = lettered[3] ? "paren" : lettered[5] === ")" ? "bracket" : "period";
        if (letter === "a") out.push(`${lettered[1]}<!-- atlas:lettered ${style} -->`);
        out.push(`${lettered[1]}1${delimiter}${" ".repeat(Math.max(1, width - 2))}${line.slice(lettered[0].length)}`);
        expected.set(indent, String.fromCharCode(letter.charCodeAt(0) + 1));
        continue;
      }
    }
    // A new paragraph at or left of a lettered list ends it.
    if (wasBlank && !blank) {
      const indent = /^\s*/.exec(line)?.[0].length ?? 0;
      for (const key of [...expected.keys()]) if (indent <= key) expected.delete(key);
    }
    out.push(line);
  }
  return out.join("\n");
}

function sourceOf(node: Nodes, file: VFile): string {
  const start = node.position?.start.offset;
  const end = node.position?.end.offset;
  if (start === undefined || end === undefined) return "";
  return String(file.value).slice(start, end);
}

function isParent(node: Nodes): node is Nodes & Parent {
  return "children" in node && Array.isArray((node as Parent).children);
}

/** Every node under `node`, parents before children, in document order. */
function* walk(node: Nodes): Generator<Nodes> {
  yield node;
  if (isParent(node)) for (const child of [...node.children]) yield* walk(child as Nodes);
}

function text(value: string): Text {
  return { type: "text", value };
}

function span(className: string, children: PhrasingContent[]): PhrasingContent {
  return { type: "emphasis", data: { hName: "span", hProperties: { className: [className] } }, children };
}

function plainText(node: Nodes): string {
  if (node.type === "text" || node.type === "inlineCode" || node.type === "inlineMath") return node.value;
  if (isParent(node)) return node.children.map((child) => plainText(child as Nodes)).join("");
  return "";
}

/** Nests the content between fence paragraphs into div nodes, in every container. */
function nestDivs(parent: Parent, file: VFile): void {
  const out: RootContent[] = [];
  const stack: Blockquote[] = [];
  for (const child of parent.children as RootContent[]) {
    if (isParent(child as Nodes) && child.type !== "paragraph" && child.type !== "heading")
      nestDivs(child as Parent, file);
    const target = stack.at(-1)?.children ?? out;
    if (child.type === "paragraph") {
      const source = sourceOf(child, file).trim();
      const open = FENCE_OPEN.exec(source);
      if (open) {
        const attributes = open[1] ? parseAttributes(open[1]) : { id: "", classes: [open[2] ?? ""], pairs: {} };
        const div: Blockquote = { type: "blockquote", children: [], data: { atlasDiv: attributes } };
        target.push(div);
        stack.push(div);
        continue;
      }
      if (FENCE_CLOSE.test(source) && stack.length) {
        stack.pop();
        continue;
      }
    }
    (target as RootContent[]).push(child);
  }
  parent.children = out as Parent["children"];
}

/** Attaches `{#eq-…}` to the display equation before it, and turns a paragraph holding only an image into a figure. */
function equationsAndFigures(tree: Root, file: VFile): void {
  for (const node of walk(tree)) {
    if (!isParent(node)) continue;
    const children = node.children as RootContent[];
    for (let index = 0; index < children.length; index++) {
      const child = children[index]!;
      const previous = children[index - 1];
      if (child.type === "paragraph" && previous?.type === "table") {
        const caption = TABLE_CAPTION.exec(sourceOf(child, file));
        if (caption) {
          const attributes = parseAttributes(caption[2] ?? "");
          const inline = captionInline(child);
          const figure: Blockquote = {
            type: "blockquote",
            data: { hName: "figure", atlasDiv: { ...attributes, classes: ["atlas-table", ...attributes.classes] } },
            children: [
              { type: "paragraph", data: { hName: "figcaption" }, children: inline },
              previous as unknown as Paragraph,
            ],
          };
          children.splice(index - 1, 2, figure as unknown as RootContent);
          index--;
          continue;
        }
      }
      if (child.type === "paragraph" && previous?.type === "math") {
        const label = ATTRIBUTES_ONLY.exec(sourceOf(child, file));
        if (label) {
          const attributes = parseAttributes(label[1] ?? "");
          previous.data = { ...previous.data, atlasDiv: attributes };
          children.splice(index--, 1);
          continue;
        }
      }
      if (child.type === "paragraph" && !child.data?.hName && child.children[0]?.type === "image") {
        const [image, ...rest] = child.children as [Image, ...PhrasingContent[]];
        const tail = rest.map((part) => (part.type === "text" ? part.value : "\u0000")).join("");
        const attributes = ATTRIBUTES_ONLY.exec(tail);
        if (rest.length && !attributes) continue;
        const parsed = attributes ? parseAttributes(attributes[1] ?? "") : { id: "", classes: [], pairs: {} };
        const figure: Blockquote = {
          type: "blockquote",
          data: { hName: "figure", atlasDiv: { ...parsed, classes: ["atlas-figure", ...parsed.classes] } },
          children: [
            { type: "paragraph", data: { hName: "div", hProperties: { className: ["atlas-figure-image"] } }, children: [image] },
          ],
        };
        if (image.alt)
          figure.children.push({ type: "paragraph", data: { hName: "figcaption" }, children: [text(image.alt)] });
        children[index] = figure;
      }
    }
  }
}

/** Reads `{#id .class}` off the end of a heading. */
function headingAttributes(heading: Heading): Attributes | null {
  const last = heading.children.at(-1);
  if (last?.type !== "text") return null;
  const match = TRAILING_ATTRIBUTES.exec(last.value);
  if (!match) return null;
  last.value = last.value.slice(0, match.index);
  if (!last.value) heading.children.pop();
  return parseAttributes(match[1] ?? "");
}

function classes(node: Nodes, ...names: string[]): void {
  const data = (node.data ??= {});
  const properties = (data.hProperties ??= {});
  const existing = properties.className;
  const list = Array.isArray(existing) ? existing.map(String) : existing ? [String(existing)] : [];
  properties.className = [...list, ...names.filter(Boolean)];
}

function setId(node: Nodes, id: string): void {
  if (!id) return;
  const data = (node.data ??= {});
  (data.hProperties ??= {}).id = id;
}

const NOTE_FILE = /^([a-z0-9][a-z0-9-]*)\.qmd(#.*)?$/;
const CONCEPT_FILE = /^(?:\.\.\/)?concepts\/([a-z0-9][a-z0-9-]*)\.qmd(#.*)?$/;

/** A relative .qmd link goes to the matching note or concept route. */
export function noteHref(url: string, base = "/notes/"): string {
  const concept = CONCEPT_FILE.exec(url);
  if (concept) return `/concepts/${concept[1]}${concept[2] ?? ""}`;
  const match = NOTE_FILE.exec(url);
  return match ? `${base}${match[1]}${match[2] ?? ""}` : url;
}

const LOCATOR = String.raw`(?:,\s*[^\];@]+)?`;
const BRACKETED = String.raw`\[(-?@[\w.:/-]*\w${LOCATOR}(?:\s*;\s*-?@[\w.:/-]*\w${LOCATOR})*)\]`;
const BARE = String.raw`(?<![\w@.\\])@([\w][\w.:/-]*\w|\w)`;
const CITATION = new RegExp(`${BRACKETED}|${BARE}`, "g");

/** Replaces `@def-x`, `[-@def-x]` and citations in a text node with links and spans. */
function references(
  value: string,
  resolve: (key: string) => Reference | undefined,
): PhrasingContent[] | null {
  const out: PhrasingContent[] = [];
  let last = 0;
  let changed = false;
  for (const match of value.matchAll(CITATION)) {
    const at = match.index ?? 0;
    const items = match[1]
      ? match[1].split(";").map((item) => item.trim())
      : [`@${match[2] ?? ""}`];
    const keys = items.map((item) => {
      const [head, ...rest] = item.split(",");
      return { suppress: item.startsWith("-"), key: head!.trim().replace(/^-?@/, ""), locator: rest.join(",").trim() };
    });
    const crossReferences = keys.every(({ key }) => CROSS_REFERENCE_PREFIXES.has(key.split("-")[0]!.toLowerCase()) && key.includes("-"));
    if (at > last) out.push(text(value.slice(last, at)));
    if (crossReferences) {
      keys.forEach(({ key, suppress }, index) => {
        if (index) out.push(text(", "));
        const id = key.charAt(0).toLowerCase() + key.slice(1);
        const reference = resolve(id);
        if (reference) {
          const link: Link = {
            type: "link",
            url: reference.href,
            data: { hProperties: { className: ["atlas-ref"] } },
            children: [text(suppress ? reference.number : reference.label)],
          };
          out.push(link);
        } else out.push(span("atlas-ref-missing", [text(`?@${key}`)]));
      });
    } else {
      // Citations read references.bib: "(Stewart, Clegg and Watson 2021, p. 836)" in brackets, "Ruder (2016)" bare.
      // A key the bibliography lacks keeps its raw form, so a missing entry shows.
      const bib = bibliography();
      const known = keys.every(({ key }) => bib.has(key));
      if (!known) {
        const label = keys.map(({ key, locator }) => (locator ? `${key}, ${locator}` : key)).join("; ");
        out.push(span("atlas-cite", [text(match[1] ? `[${label}]` : label)]));
      } else {
        const parts = keys.map(({ key, locator, suppress }) => {
          const entry = bib.get(key)!;
          const who = suppress ? "" : `${authorList(entry.authors)} `;
          return `${who}${match[1] ? entry.year : `(${entry.year}${locator ? `, ${locator}` : ""})`}${match[1] && locator ? `, ${locator}` : ""}`;
        });
        const label = match[1] ? `(${parts.join("; ")})` : parts.join("; ");
        const titles = keys.map(({ key }) => bib.get(key)!.title).join("; ");
        out.push({ type: "text", value: "", data: { hName: "span", hProperties: { className: ["atlas-cite"], title: titles }, hChildren: [{ type: "text", value: label }] } } as unknown as PhrasingContent);
      }
    }
    last = at + match[0].length;
    changed = true;
  }
  if (!changed) return null;
  if (last < value.length) out.push(text(value.slice(last)));
  return out;
}

/** The lead of a block: "Definition 1.2.1 (Group)." as a span at the start of its first paragraph. */
function lead(label: string, title: PhrasingContent[] | null, className: string): PhrasingContent {
  const parts: PhrasingContent[] = [span("atlas-block-label", [text(label)])];
  if (title?.length) parts.push(text(" ("), ...title, text(")"));
  parts.push(text(". "));
  return span(className, parts);
}

function prependLead(div: Blockquote, head: PhrasingContent): void {
  const first = div.children[0];
  if (first?.type === "paragraph") first.children.unshift(head);
  else div.children.unshift({ type: "paragraph", children: [head] });
}

/** A block's title: its `name` attribute, or a heading at its very start, which is then removed. */
function blockTitle(div: Blockquote, attributes: Attributes): PhrasingContent[] | null {
  if (attributes.pairs.name) return inline(attributes.pairs.name);
  const first = div.children[0];
  if (first?.type === "heading") {
    div.children.shift();
    return first.children;
  }
  return null;
}

/** Parses a short piece of Markdown, a block title for example, into inline content. */
function inline(source: string): PhrasingContent[] {
  const tree = unified().use(remarkParse).use(remarkGfm).use(remarkMath).parse(source) as Root;
  const first = tree.children[0];
  return first?.type === "paragraph" ? first.children : [text(source)];
}

/** The remark transform: structure, numbers, references, heads, identifiers. Fills `result` as it goes. */
function atlas(context: NoteContext, result: { headings: HeadingEntry[]; references: Map<string, Reference> }) {
  return (tree: Root, file: VFile) => {
    nestDivs(tree, file);
    equationsAndFigures(tree, file);

    // Lists after a lettered mark take letters.
    for (const node of walk(tree)) {
      if (!isParent(node)) continue;
      const children = node.children as RootContent[];
      for (let index = 0; index < children.length; index++) {
        const child = children[index]!;
        const mark = child.type === "html" ? LETTERED_MARK.exec(child.value.trim()) : null;
        if (mark) {
          const list = children[index + 1];
          if (list?.type === "list") {
            const style = mark[1]!;
            (list as List).data = {
              ...list.data,
              atlasLettered: style,
              hProperties: { type: "a", className: ["atlas-lettered", `atlas-lettered-${style}`] },
            };
          }
          children.splice(index--, 1);
        }
      }
    }

    // Numbers: each kind of block keeps its own count within the section. Equations and figures count within the
    // chapter, as the tomes count them.
    const counts = new Map<string, number>([
      ["eq", context.before?.eq ?? 0],
      ["fig", context.before?.fig ?? 0],
      ["tbl", context.before?.tbl ?? 0],
    ]);
    const next = (kind: string) => {
      const count = (counts.get(kind) ?? 0) + 1;
      counts.set(kind, count);
      const within = kind === "eq" || kind === "fig" || kind === "tbl" ? (context.chapter ?? "") : (context.section ?? "");
      return within ? `${within}.${count}` : String(count);
    };
    const heads: Array<() => void> = [];
    const explicit = new Set<string>();
    for (const node of walk(tree)) {
      if (node.type === "heading") {
        const attributes = headingAttributes(node);
        if (attributes) {
          setId(node, attributes.id);
          if (attributes.id) explicit.add(attributes.id);
          classes(node, ...attributes.classes);
        }
      }
      if (node.type === "math") {
        const number = next("eq");
        const id = node.data?.atlasDiv?.id || `eq-display-${number.replace(/\./g, "-")}`;
        result.references.set(id, { label: `Equation ${number}`, number, href: `#${id}` });
        node.data = {
          ...node.data,
          hName: "div",
          hProperties: { id, className: ["atlas-equation"] },
          hChildren: [
            { type: "element", tagName: "div", properties: { className: ["math", "math-display"] }, children: [{ type: "text", value: node.value }] },
            { type: "element", tagName: "span", properties: { className: ["atlas-equation-number"] }, children: [{ type: "text", value: `(${number})` }] },
          ],
        };
        continue;
      }
      const attributes = node.data?.atlasDiv;
      if (!attributes) continue;
      const prefix = attributes.id.split("-")[0] ?? "";
      if (node.type !== "blockquote") continue;
      const div = node;
      if (div.data?.hName === "figure") {
        setId(div, attributes.id);
        classes(div, ...attributes.classes);
        if (prefix === "tbl" && attributes.id) {
          const number = next("tbl");
          result.references.set(attributes.id, { label: `Table ${number}`, number, href: `#${attributes.id}` });
          const caption = div.children[0];
          const label = span("atlas-block-label", [text(`Table ${number}`)]);
          if (caption?.type === "paragraph") caption.children.unshift(label, text(". "));
        }
        if (prefix === "fig" && attributes.id) {
          const number = next("fig");
          result.references.set(attributes.id, { label: `Figure ${number}`, number, href: `#${attributes.id}` });
          const caption = div.children[1];
          const label = span("atlas-block-label", [text(`Figure ${number}`)]);
          if (caption?.type === "paragraph") caption.children.unshift(label, text(". "));
          else div.children.push({ type: "paragraph", data: { hName: "figcaption" }, children: [label] });
        }
        continue;
      }
      div.data = { ...div.data, hName: "div" };
      setId(div, attributes.id);
      const kind = BLOCK_KINDS[prefix];
      const unnumbered = attributes.classes.map((name) => [name, UNNUMBERED_KINDS[name]] as const).find(([, name]) => name);
      if (kind && attributes.id) {
        const number = next(prefix);
        const label = `${kind.name} ${number}`;
        result.references.set(attributes.id, { label, number, href: `#${attributes.id}` });
        classes(div, "atlas-block", `atlas-${kind.className}`, ...attributes.classes);
        const title = blockTitle(div, attributes);
        heads.push(() => prependLead(div, lead(label, title, "atlas-block-head")));
      } else if (unnumbered) {
        const [name, label] = unnumbered;
        classes(div, "atlas-block", `atlas-${name}`, ...attributes.classes.filter((other) => other !== name));
        const title = blockTitle(div, attributes);
        heads.push(() => {
          prependLead(div, lead(label!, title, "atlas-block-head"));
          if (name === "proof") {
            const end = span("atlas-qed", [text("∎")]);
            const last = div.children.at(-1);
            if (last?.type === "paragraph") last.children.push(end);
            else div.children.push({ type: "paragraph", data: { hProperties: { className: ["atlas-qed-line"] } }, children: [end] });
          }
        });
      } else classes(div, ...attributes.classes);
    }

    // Identifiers for the headings that have none, and the contents list beside the note.
    const slug = slugger();
    for (const id of explicit) slug(id);
    for (const node of walk(tree)) {
      if (node.type !== "heading") continue;
      const label = plainText(node).trim();
      let id = String(node.data?.hProperties?.id ?? "");
      if (!id) {
        id = slug(label);
        setId(node, id);
      }
      result.references.set(id, result.references.get(id) ?? { label, number: label, href: `#${id}` });
      if (node.depth === 2 || node.depth === 3) result.headings.push({ id, text: label, depth: node.depth });
    }

    // Cross-references and links to other notes. The text nodes are gathered first, so nothing this pass adds is
    // read again.
    const resolve = (id: string) => result.references.get(id) ?? context.external?.(id);
    const texts: Array<[Parent, Text]> = [];
    for (const node of walk(tree)) {
      if (node.type === "link") node.url = noteHref(node.url, context.noteBase);
      if (!isParent(node) || node.type === "link") continue;
      for (const child of node.children) if (child.type === "text") texts.push([node, child]);
    }
    for (const [parent, child] of texts) {
      const replaced = references(child.value, resolve);
      if (replaced) {
        const children = parent.children as PhrasingContent[];
        children.splice(children.indexOf(child), 1, ...replaced);
      }
    }

    for (const head of heads) head();
  };
}

function processor(context: NoteContext, result: { headings: HeadingEntry[]; references: Map<string, Reference> }) {
  return unified()
    .use(remarkParse)
    .use(remarkGfm)
    .use(remarkMath)
    .use(() => atlas(context, result))
    .use(remarkRehype, { allowDangerousHtml: true })
    .use(rehypeKatex)
    .use(rehypeStringify, { allowDangerousHtml: true });
}

/** A note's body, or any Quarto Markdown, as HTML with its headings and the numbers it gave out. */
export function renderNoteBody(source: string, context: NoteContext = {}): Rendered {
  const result = { headings: [] as HeadingEntry[], references: new Map<string, Reference>() };
  const html = String(processor(context, result).processSync(prepare(source)));
  return { html, ...result };
}

/** Markdown from a volume, a preface for example, as HTML. */
export function renderMarkdown(source: string): string {
  return renderNoteBody(source).html;
}

/** One line of Markdown, a source reference for example, as HTML without the paragraph around it. */
export function renderInline(source: string): string {
  return renderMarkdown(source)
    .trim()
    .replace(/^<p>([\s\S]*)<\/p>$/, "$1");
}
