# Notes and Style

Atomic notes under `notes/<id>.qmd` hold one self-contained idea per file in Quarto Markdown. The repository currently contains 18 notes (15 `ai-*` notes and 3 `math-*` notes), all with `type: concept` and `status: draft`. Every note follows the frontmatter contract in `atlas/notes.py` and the house style rules in `STYLE.md`.

## Note Frontmatter Schema

A note begins with a YAML header between `---` lines. Once other notes or volumes reference an `id`, that `id` never changes.

| Field | Type | Rule |
|---|---|---|
| `id` | String | Lowercase letters, digits, and hyphens (`^[a-z0-9][a-z0-9-]*$`), equal to `<id>.qmd` and unique in `notes/`. |
| `title` | String | Non-empty display title. Becomes the level-1 heading on the site and a level-2 section heading in tomes. |
| `type` | Enum | One of `concept`, `method`, `result`, `person`, `project`, `decision`, or `source`. |
| `tags` | List of strings | Informal topic tags for discovery on `/notes` and in static Quarto listings. |
| `links` | List of mappings | Typed `{to, rel}` links where `to` is an existing note ID and `rel` is `depends-on`, `refines`, `contradicts`, `example-of`, `part-of`, or `see-also`. |
| `status` | String | Defaults to `draft` when omitted. |
| `created` | Date (`YYYY-MM-DD`) | Optional creation date shown in metadata tables. |

```markdown
---
id: gradient-descent
title: Gradient descent
type: method
tags: [optimization, training]
links:
  - to: loss-function
    rel: depends-on
status: draft
created: 2026-11-08
---

Gradient descent lowers a [loss function](loss-function.qmd) by steps against its gradient,
$\theta \leftarrow \theta - \eta \nabla L(\theta)$ [@source2024].

![Gradient descent path on a convex loss.](/figures/out/gradient-descent-path){#fig-gradient-path}

## Step Size Choice

Subsections start at `##` because the note title supplies the top heading.
```

Inline links to another note use plain relative paths such as `[loss function](loss-function.qmd)` or `[loss function](loss-function.qmd#part)`. `atlas check` verifies that every frontmatter link target and every inline `.qmd` note link resolves to a valid note ID. Links from a note to a canonical concept use `../concepts/<id>.qmd`.

## Quarto Blocks and Numbering

Notes use Pandoc and Quarto fenced divs, display equations, figures, and captioned tables that both `web/src/lib/markdown.ts` and `atlas/text.py` plus `latex/preamble.tex` render with identical numbering rules.

| Construct | Syntax Prefix | Numbering Scope | Example Label |
|---|---|---|---|
| Definition | `::: {#def-...}` | Section | `Definition 1.2.1` |
| Theorem family | `#thm-`, `#lem-`, `#cor-`, `#prp-`, `#cnj-` | Section | `Theorem 1.2.1` |
| Worked example | `::: {#exm-...}` | Section | `Example 1.2.1` |
| Exercise | `::: {#exr-...}` | Section | `Exercise 1.2.1` |
| Solution or remark | `#sol-`, `#rem-` | Section | `Remark 1.2.1` |
| Display equation | `$$ ... $$ {#eq-...}` | Chapter | `(1.1)` |
| Figure | `![Caption.](/figures/out/<name>){#fig-...}` | Chapter | `Figure 1.1` |
| Table | `: Caption. {#tbl-...}` | Chapter | `Table 1.1` |

Each numbered block kind keeps its own counter inside the section, while equations, figures, and tables count continuously across the whole chapter. Both web and print renderers number every display equation automatically, even without an explicit ID. Authors add an explicit `#eq-...` ID whenever later prose or an exercise cites that equation with `@eq-...`.

Unnumbered blocks use classes such as `::: {.proof}`, `::: {.remark}`, and `::: {.solution}`. Proofs end with a filled square (`∎`) in both the web renderer and LuaLaTeX. Headings inside a note remain unnumbered signposts so three-part numbers such as `1.2.1` belong exclusively to blocks.

Exercises live in separate `#exr-` blocks, graded from routine to thoughtful, with lettered parts (`(a)`, `a.`, or `a)`) on separate lines and explicit variable ranges. Wide tables carry the `.nowrap` attribute after the caption ID.

## Editorial Style Rules

`STYLE.md` defines the editorial rules for every Atlas section so books read as one coherent text across volumes.

Books progress linearly from first principles, and each section uses only material from earlier sections. Every section covers one self-contained idea and defines each concept once before its first use. Authors move from concrete cases to abstract definitions without loss of rigor, avoid premature assertions, and select references strictly on merit.

A section opens with a clear introductory paragraph that states what the object is and why it matters before any analogy. Prose omits empty stage setup, writing-step roadmaps such as "first we prove", and meta remarks that explain editorial decisions. Chapter and section overviews list linked titles and substantive summaries rather than step narration.

Paragraphs build one connected argument with varied sentence length and no parenthetical asides such as ", for example,", ", say,", ", namely,", or "in fact". Authors introduce official terms in bold at first use with the term before its explanation, rather than informal names followed by "is called X". Explanations use law-precise wording (identity, inverse, commutative, associative, distributive) rather than metaphors. Prose stays declarative with no self-referential phrases ("this section", "so far") and no forward pointers to later chapters. Exercises identify every reused earlier object with an explicit cross-reference (`@eq-...`, `@fig-...`, `@tbl-...`).

## Mathematical and Figure Conventions

Mathematical notation in `STYLE.md` aligns with `concepts/NOTATION.md` across every book and concept page:

- **Sets and signatures**: Introduce sets in set-builder notation at first use and write mappings with set symbols (`f : ℝ → ℝ`). Write algebraic structures as tuples with operation signatures such as `(F, +, ·)` and `(V, +, ·)`.
- **Vectors, scalars, and sums**: Use bold symbols for vectors (`v`, `0`), italic letters for scalars, and `bmatrix` brackets for column vectors and matrices. Use parentheses `(a, b)` for inline components, reserve angle brackets for inner products, write `‖v‖` for magnitude, and pair sigma notation with expanded sums.
- **Logic and precision**: Use `⊻` for exclusive or and `∧` for conjunction without symbol reuse on the same page. Worked examples prefer simple fractions and small integers, and they display at most three decimal places unless extra digits serve the example.
- **Displays and layout**: Lead with prose, then a figure, then a centered display equation, then a definition box only when precision requires a box. Surround every display equation with blank lines and end it with punctuation after a sentence that introduces it with a colon.
- **Figures and geometry**: Generate every figure from `figures/*.py` in Atlas colors with a plain-text caption (no math in captions) and a `#fig-...` ID. Visuals, boxes, legends, and swatches use crisp 90-degree corners and clean rules with no rounded corners or decorative taglines.

## Citations and Quotations

When a section adopts a standard textbook definition, the text quotes the reference word for word inside a blockquote. An introductory sentence names the book, and the citation includes a page locator such as `[@source2024, p. 120]`. Paraphrase never stands in for a quotation, and quotations never extend beyond what the cited passage states.

Every cited work has a BibTeX entry in `references.bib`. The volume YAML records its short source code on the section's `sources` field and in the volume's `sources` table.
