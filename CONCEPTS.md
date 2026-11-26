# Atlas Concept Registry

## Status

This document records a proposal for later work. It does not describe an implemented system. No registry, generated concept pages, or metadata migrations are part of this document.

## Purpose

Atlas needs stable connections between books without direct links between every pair of books. A concept registry can provide those connections through canonical concept identities. Each book can introduce, formalize, or apply a concept at the depth that its reading path needs.

The registry centralizes identity rather than exposition. Definitions and explanations remain in book sections. The build generates links from declarations instead of searching prose for possible connections.

## Design Principles

A concept has one identity, but it can have several valid treatments. A registry entry answers “What is this?” A book section answers “How does this reading path teach it?”

Concept entries can exist before any book treats them. These entries provide stable destinations for planned material without broken book-to-book links. A new treatment changes only the metadata of its section. The build derives the remaining connections.

The system does not need a dense graph of direct book links. Readers move between books through meaningful concept relationships.

## Concept Entries

Each concept has a small registry file with a stable ID, a title, a short disambiguation, and optional relationships.

```yaml
# concepts/coordinate-vector.yml
id: coordinate-vector
title: Coordinate vector
summary: A vector viewed as an ordered tuple of real components.
broader: vector
```

```yaml
# concepts/linear-transformation.yml
id: linear-transformation
title: Linear transformation
summary: A map between vector spaces that preserves addition and scalar multiplication.
depends_on: [vector]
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

## Generated Concept Pages

The build can generate one page for each registry entry. The page aggregates treatments from declarations rather than storing a manual list of books.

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

Book sections link to the concept page. The concept page links back to every treatment. The same mechanism creates concept indexes, prerequisite views, and book-to-book paths.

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

The Interpretability section introduces `coordinate-vector`. It does not claim to provide the complete treatment of `vector`.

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
- Roles and relationship types use their controlled vocabularies.
- Every declared note exists.
- A section does not apply a concept before its introduction in the same reading path unless it declares `assumes`.
- Duplicate reference treatments require editorial review.

Validation reports errors against source metadata. It does not infer concept identity from similar wording.

## Editorial Boundaries

The registry does not impose one explanation, one notation, or one sequence across books. Each book retains its pedagogical order and its appropriate level of detail.

The registry also does not infer that two terms are synonyms or that two similar passages describe the same concept. Those decisions require editorial judgment. The registry records those decisions once and makes them reusable.

## Future Pilot

A future pilot can start with `vector`, `coordinate-vector`, and `linear-transformation`. It can connect the Interpretability opening section with the existing Algebra vector sections. `embedding-matrix` and `unembedding-matrix` can follow after the first links work.

The pilot needs only registry entries, section declarations, generated concept pages, and validation. It does not need a complete ontology or connections across the entire library.
