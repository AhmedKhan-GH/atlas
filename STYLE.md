# Atlas house style

These are the rules every Atlas section follows. They come from the founder's corrections while sections 19.1 and 19.2 of *Algebra from Arithmetic to Tensors* were drafted. Each rule gives a rejected sentence and the version that replaced it, where one exists. Every brief to a drafting agent should include this file, and the editor pass checks drafts against it.

## The book as a whole

- **The books are linear.** A reader with no prior experience starts at the beginning and ends as an expert. Each section may use only what earlier sections teach.
- **Every section is self-contained.** One idea per section, short enough to read in one sitting. A topic that needs several ideas gets several sections.
- **Define once.** Each concept is defined in exactly one section, before its first use. Later sections cite that definition and never repeat it.
- **Concrete before abstract, without loss of rigour.** Generality comes first in spirit: an object is not its representation, and a kind is defined by its operations. A vector is not its list of components, and a matrix is never a "grid".
- **No premature assertions.** An example, remark or exercise may use only what is already established or evident without computation.
- **Sources are chosen on merit,** never because a book is free or already owned. Each section's `sources` field in the volume names the texts it draws on.

## Opening a section

- **Begin with a proper introductory paragraph** that says what the object is and why it matters. Only then give an analogy or a motivating example.
  - Rejected: an opening that starts cold on an analogy ("To describe the wind, …").
- **No scene-setting filler.** Every sentence states something.
  - Rejected: "Picture the wind blowing across a weather station."
  - Accepted: "Wind blowing at 20 kilometres per hour towards the north-east has a velocity with two parts, a speed and a direction."
- **Overviews are substantive, not roadmaps.** A chapter opens with linked section titles and summaries. A section opens with a concise summary followed by linked Contents. Do not narrate a sequence of writing steps such as “first we prove” or “next we show”. Introduce each concept where it is needed and elaborate on it there.

## Sentences and paragraphs

- **Paragraphs flow, in the manner of Griffiths.** Sentences connect through clauses that carry the reasoning (because, so, since, which, once, while), vary in length, and build one argument per paragraph. A paragraph should read aloud as one continuous thought.
  - Rejected: "Its speed alone, say 20 kilometres per hour, does not tell you where the wind is going."
  - Accepted: "Speed alone does not determine velocity, because the same speed could carry wind in any direction."
- **Concise is not choppy.** Avoid stubby standalone sentences and lists of short declaratives, but give each simple concept one statement, not three.
  - Rejected: "Many quantities in mathematics and science are specified by a single real number once a unit has been chosen. Temperature, mass, and elapsed time all work this way. In vector algebra, an ordinary real number is called a scalar."
  - Accepted: "A scalar is a single real number, which is enough to describe a quantity that has only a magnitude, such as a temperature of 20 degrees or a mass of 3 kilograms."
- **Never bundle a definition, a negation and a reason into one sentence.** Make a plain claim and let it run into its equation with a colon: "So vector addition is commutative:" followed by the display.
- **No interrupting asides.** Never break a sentence with ", for example,", ", for instance,", ", say,", ", namely,", "in fact" or "in the same way". Build the example into the sentence itself.
- **Coordinate verbs.** Write "describe and combine quantities", not "describe quantities and to combine them".
- **No needless articles** when speaking of a quantity or class in general.
  - Rejected: "the velocity of the wind", "whose elements are the scalars".
  - Accepted: "the velocity of wind", "whose elements are scalars", "addition is exclusive or", "coefficients are components".
- **Complete, natural sentences.** No fragments, no semicolon chains, and no "that"-clause as a subject.
  - Rejected: "that five is odd is invariant".
- **Address the reader as "you"** where a step is the reader's to take ("If you take the step **u** and then the step **v** …").

## Terms and definitions

- **Use official terms from the start, in bold at first use.** Never introduce an informal word and rename it.
  - Rejected: "a size, called its magnitude".
  - Accepted: "A **vector** is a quantity that has both a **magnitude** and a direction."
- **Term first, then what it is.** Never ", called X," or "… is called X".
  - Rejected: "… and that single step is called their sum."
  - Accepted: "The **sum** of **u** and **v** is the single step that takes you to the same place as the step **u** followed by the step **v**."
- **Introduce each thing once.** Never introduce an object and then define a second term restating the same property. Name both in one place.
  - Accepted: "The **zero vector** **0** is the step from a point to itself, drawn as a dot. It is the **additive identity**, the vector that leaves every vector unchanged when added to it:"
- **Define every term at its first use,** including set notation, and never use undefined jargon (such as "summands").
- **Define things directly, never by a contrast that muddies them.**
  - Rejected: "a point is a fixed place, whereas a vector is a step that can start anywhere", since points are vectors from the origin.
- **Use law-precise wording, never metaphors.** Describe properties in the terms of the laws (identity, inverse, distributes, commutative, associative).
  - Rejected: "−**v** undoes **v**".
  - Accepted: "Every vector **v** has an inverse −**v**, and their sum is the additive identity **0**."
- **Definitions are tight.** They state the set, the operations and the conditions, with quantifiers ("for all **u**, **v** ∈ V", "the unique scalars"), and they are general where generality is honest. A vector space is defined over a field, not over ℝ alone.
- **Follow a standard textbook's definition** where one exists, quote it and cite it with a page.
  - Rejected: "two arrows represent the same vector when one slides onto the other".
  - Accepted: Stewart's definition, a quantity with magnitude and direction, with equal vectors having the same magnitude and direction.

## References inside the text

- **Be declarative, never referential.** Never refer to the text itself: "this section", "this chapter", "so far", "the examples below", "of this kind", "these vectors".
  - Rejected: "The vector spaces of this section".
  - Accepted: "Example vector spaces".
- **No back-references that make the reader resolve context.** Name the thing again instead of writing "like these", "such a", "these facts", "this property" or "that observation".
- **No forward pointers** to later chapters or sections.
  - Rejected: "Chapter 49 studies vector spaces in general."
- **No reminders of where the reader met something.**
  - Rejected: "which you met as the Cartesian plane in Section 9.1".
  - A bare parenthetical back-reference to a prerequisite, such as "(Chapter 12)", is fine where it helps.
- **Identify reused objects explicitly in questions.** When an exercise or worked question uses an earlier figure, table, equation, example, definition or section, name the object and include its cross-reference at the point of use.
  - Rejected: "Use the toy unembedding matrix $U$."
  - Accepted: "Use the unembedding matrix $U$ in @eq-unembedding-matrix."
- **No meta remarks** that explain why the book does something. A remark must add mathematics.
  - Rejected: a remark titled "Why name the laws".

## Notation

- **Sets are introduced in set-builder notation** where they first appear, with the symbol used thereafter: ℝ² = {(x, y) : x, y ∈ ℝ}, ℝ⁺ = {x ∈ ℝ : x > 0}, 𝔽₂ = {0, 1}, 𝒫ₙ = {Σᵢ aᵢxⁱ : aᵢ ∈ ℝ}.
- **Use set symbols wherever possible:** f : ℝ → ℝ, a + bi ∈ ℂ, a, b ∈ ℝ.
- **Vectors** are bold, as in **v**. Column vectors and matrices use square brackets (`bmatrix`) in displays, book-wide. Inline components use parentheses, (a, b), the same as points. Angle brackets are kept free for inner products.
- **Magnitude** is ‖**v**‖, so it never collides with the absolute value |c|. Mention once that |**v**| is also common.
- **Sums of terms** carry sigma notation alongside the expanded form: c₁**v**₁ + ⋯ + cₖ**v**ₖ = Σᵢ cᵢ**v**ᵢ.
- **Structures are tuples.** A set with operations is written as a tuple, with each operation's signature: a field is $(\mathbb{F}, +, \cdot)$ with $+ \colon \mathbb{F} \times \mathbb{F} \to \mathbb{F}$, a vector space is $(V, +, \cdot)$ with $\cdot \colon \mathbb{F} \times V \to V$, and the growth factors are $(\mathbb{R}^{+}, \oplus, \odot)$. The set alone names the structure once the operations are understood.
- **Logic uses logic symbols:** ⊻ for exclusive or and ∧ for conjunction. Never reuse a symbol that means something else on the same page.

## Page structure

- **Lead with prose, then the picture, then the centred formula, then the box.** A page is never a list of definition boxes. Use few definition boxes, only for terms that need precision.
- **Breaks are purposeful:** definitions, figures, tables and displayed equations. Paragraphs carry everything else.
- **Every displayed equation is centred,** sits on its own lines with a blank line before and after, and ends with punctuation. A sentence leads into its display with a colon.
- **Displayed equations are numbered universally.** The web and tome renderers number every display, including unlabeled ones. Give an explicit `#eq-…` ID to any equation that later text or a question references, and cite that ID instead of a figure that merely shows the same object.
- **Examples are boxed** (`#exm-`), worked step by step. Material that develops the main idea, such as bases or a change of basis, belongs in the text with its own heading, not in an example box.
- **Block titles say plainly what the block contains,** and definitions are titled by the term they define. No abstract labels.
- **Tables** summarise laws, rules and examples. A table carries a caption with an id, `: Example vector spaces. {#tbl-…}`, which numbers it per chapter. Laws go in a table of name, rule and meaning, and wide tables are marked `.nowrap` and fit the text width.
- **Figures** are drawn for every idea that has a picture. They are generated from `figures/*.py` in the Atlas colours and carry an id, `![Plain caption.](/figures/out/name){#fig-…}`. Captions are plain text with no maths, and the text refers to figures and tables by reference (`@fig-…`, `@tbl-…`).
- **Crisp geometry, never soft decoration.** The Sternbild house look rejects "vibe-coded" soft styling: figures, concept maps, boxes, legends and colour swatches use sharp 90° corners (`Rectangle`, mitred joins) and crisp rules—never rounded or pill corners, and never decorative taglines.
- **Worked examples use readable precision.** Prefer simple fractions and small integers. Display at most three decimal places unless the extra digits serve the example's purpose. Preserve full precision in raw data and numerical-tolerance checks rather than in ordinary worked arithmetic.
- **Exercises** are separate `#exr-` blocks, graded from routine to thoughtful, with lettered parts on separate lines and the range of every variable stated.

## Citations and quotations

- **Quote the reference text word for word** where it defines a term, in a blockquote introduced by a sentence naming the book. Cite it with a page: `[@stewart2021calculus, p. 839]`.
- **Every cited work has an entry in `references.bib`,** and the section's `sources` field lists it by its code.
- **Paraphrase never passes as quotation,** and a quotation never runs beyond what the source says.
