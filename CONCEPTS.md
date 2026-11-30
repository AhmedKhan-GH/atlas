# Atlas Concept Registry

## Status

Canonical concept pages are implemented. Each concept has a Quarto Markdown file at `concepts/<id>.qmd`. Its YAML front matter records identity and relationships, and its body holds canonical exposition. The initial pages are section skeletons for later drafting. `concepts/TEMPLATE.md` and `concepts/NOTATION.md` govern new pages.

## Purpose

Atlas needs stable connections between books without direct links between every pair of books. The concept registry provides those connections through canonical concept identities and definitions. Each book links to the canonical page instead of reintroducing the concept, then develops the depth that its reading path needs.

The registry centralizes identity and canonical exposition. The build generates links from declarations instead of searching prose for possible connections.

## Design Principles

A concept has one identity and one canonical formal treatment, but it can have several valid pedagogical treatments. A concept page answers “What is this?” A book section answers “How does this reading path motivate, apply or extend it?”

Concept entries can exist before any book treats them. These entries provide stable destinations for planned material without broken book-to-book links. A new treatment changes only the metadata of its section. The build derives the remaining connections.

The system does not need a dense graph of direct book links. Readers move between books through meaningful concept relationships.

## Concept Entries

Each concept has a canonical page with a stable ID, a title, a short disambiguation, relationships and a root flag.

```yaml
# concepts/coordinate-vector.qmd
id: coordinate-vector
title: Coordinate vector
summary: A vector viewed as an ordered tuple of real components.
depends_on: [vector]
related: []
broader: vector
root: false
```

```yaml
# concepts/linear-transformation.qmd
id: linear-transformation
title: Linear transformation
summary: A map between vector spaces that preserves addition and scalar multiplication.
depends_on: [vector]
related: []
broader:
root: false
```

The summary distinguishes the concept from nearby concepts. It does not replace a textbook definition, proof, worked example, or exercise.

A separate concept ID is appropriate when two treatments have different meanings or levels of abstraction. A treatment role alone cannot capture that distinction.

## Section Treatments

A book section declares its concepts and their treatment roles in its front matter.

```yaml
concepts:
  - id: coordinate-vector
    role: introduces
  - id: linear-transformation
    role: introduces
  - id: embedding-matrix
    role: applies
```

The initial role vocabulary has five values:

- **Introduces:** The section gives the concept's first explanation in a reading path.
- **Formalizes:** The section gives a more general or rigorous treatment.
- **Applies:** The section uses the concept in a model, method, or example.
- **Reviews:** The section recaps the concept without new material.
- **Assumes:** The section requires knowledge from another reading path.

These roles describe the section's pedagogical work. They do not claim that one treatment is the only valid explanation.

## Canonical Concept Pages

The build renders one page for each concept file. The page holds the canonical exposition and can aggregate treatments from declarations rather than storing a manual list of books.

A page presents an everyday introduction, linked prerequisites with summaries, a formal definition, an explanation, examples, related concepts and references, in that order. A formal definition uses only declared `depends_on` concepts, each with a link. A `related` link illustrates a concept and never counts as a prerequisite.

A root is a primitive notion with `root: true`, no prerequisites, an informal treatment and a citation. The `depends_on` graph is acyclic, and every page reaches a root through that graph.

Book sections link to the concept page instead of repeating its formal definition. The concept page can link back to every treatment. The same mechanism creates concept indexes, prerequisite views and book-to-book paths.

A treatment index can take this form:

```text
Coordinate vector

Broader concept: Vector

Introduced in:
  Interpretability from Circuits to Safety, Section 1.1

Formalized in:
  Algebra from Arithmetic to Tensors, Section 19.1

Used in:
  Embedding matrix
  Hidden state
  Matrix–vector product
```

## Coordinate Vector Example

The Interpretability opening section introduces vectors as ordered tuples because its immediate computations need that representation. The Algebra book can later introduce abstract vectors and explain coordinate tuples as representations relative to a basis.

The registry preserves both treatments without forcing one global definition.

```text
Vector
└── Coordinate vector
    ├── Introduced by Interpretability 1.1
    └── Formalized by Algebra 19.1

Linear transformation
├── Depends on Vector
└── Introduced by Interpretability 1.1
```

The Interpretability opening section now declares that it introduces `vector`, the canonical page whose $F^n$ section matches its list-first treatment. A basis-relative `coordinate-vector` page waits for `basis`, `span` and linear independence.

## Relationship Vocabulary

The initial registry needs only three relationship types:

- **Broader:** The target is the more general concept.
- **Depends on:** The target is necessary for the declared concept.
- **Related:** The target has a meaningful connection that the other types do not capture.

A small vocabulary keeps the registry useful and reviewable. New types need a demonstrated reader or validation need.

Narrative note links remain separate from concept relationships. Tags remain informal discovery aids rather than semantic identifiers.

## Build Validation

The build validates declarations instead of scanning prose. It applies these rules:

- Concept IDs are unique.
- Relationship targets exist, including placeholders without treatments.
- The `depends_on` graph has no cycles, and every page reaches a root through it.
- Roots have no `depends_on` entries.
- Roles and relationship types use their controlled vocabularies.
- Every declared note exists.
- A section does not apply a concept before its introduction in the same reading path unless it declares `assumes`.
- Duplicate reference treatments require editorial review.

Validation reports errors against source metadata. It does not infer concept identity from similar wording.

## Editorial Boundaries

Canonical pages impose one formal definition and one notation for each concept. Books retain their pedagogical order and their appropriate level of detail. A book can motivate, apply or extend a concept, but it links to the canonical page for the definition.

The registry does not infer that two terms are synonyms or that two similar passages describe the same concept. Those decisions require editorial judgment. The registry records those decisions once and makes them reusable.

## Initial Pages

The initial skeleton runs from the root `set` through arithmetic and `field` to `vector`. The Interpretability opening section links to `vector`. Later pages can add `basis`, a basis-relative `coordinate-vector` and `linear-transformation`, then connect the existing Algebra vector sections. `embedding-matrix` and `unembedding-matrix` can follow after the first book links work.

The system needs only concept pages, section declarations and validation. It does not need a complete ontology or connections across the entire library.
