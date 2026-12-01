# Concept Graph

Canonical concept pages under `concepts/<id>.qmd` give each foundational idea one formal definition, one shared notation, and an explicit place in a prerequisite graph. Book sections link to these canonical pages rather than duplicate formal definitions across volumes.

The registry currently holds 16 concepts, with `set` as the single root concept. The 15 non-root concepts are `addition`, `basis`, `coordinate-vector`, `dimension`, `equivalence-relation`, `field`, `function`, `integer`, `linear-combination`, `linear-independence`, `multiplication`, `natural-number`, `rational`, `span`, and `vector`. All 16 concepts currently leave `broader` blank.

```mermaid
flowchart BT
    coord["coordinate-vector"] -->|depends_on| basis["basis"]
    coord -->|depends_on| vector["vector"]
    basis -->|depends_on| vector
    vector -->|depends_on| field["field"]
    field -->|depends_on| fn["function"]
    fn -->|depends_on| root["set (root)"]
```

Excerpt of `depends_on` prerequisite links from `coordinate-vector` back to the root concept `set`.

## Concept Frontmatter Schema

Every file under `concepts/<id>.qmd` starts with a YAML header between `---` lines. `atlas/concepts.py` defines `CONCEPT_FIELDS` with seven required keys, and `atlas/check.py` rejects any concept file that omits a key.

| Field | Type | Rule |
|---|---|---|
| `id` | String | Lowercase letters, digits, and hyphens (`^[a-z0-9][a-z0-9-]*$`), equal to the filename stem `<id>`. |
| `title` | String | Non-empty display title for the concept page and index tables. |
| `summary` | String | Non-empty one-line disambiguation summary that separates this concept from nearby ideas. |
| `depends_on` | List of IDs | Definitional prerequisite concepts. Must be `[]` when `root` is `true`. |
| `related` | List of IDs | Illustrative links to nearby concepts. Never counts as a prerequisite. |
| `broader` | String or blank | Optional single ID of a more general concept, or blank (`null`). |
| `root` | Boolean | `true` for primitive notions with no prerequisites, `false` otherwise. |

```yaml
---
id: function
title: Function
summary: A rule that assigns exactly one output in a codomain to each input in a domain.
depends_on: [set]
related: []
broader:
root: false
---
```

Three controlled relationship fields connect concepts: `depends_on` for definitional prerequisites, `related` for illustrative connections, and `broader` for a more general parent concept. Narrative note links remain separate in `notes/<id>.qmd`, and tags remain informal discovery labels rather than semantic identifiers.

## Dependency Graph Rules

`atlas/check.py` validates every concept page through `check_concepts(root)` on every `atlas check` run. The validator checks metadata declarations directly instead of prose heuristics.

- Every key in `CONCEPT_FIELDS` exists in the YAML header, with non-empty `title` and `summary`.
- Each `id` matches `^[a-z0-9][a-z0-9-]*$`, matches `<id>.qmd`, and appears once across `concepts/`.
- `root` is a YAML boolean (`true` or `false`), and `broader` is either a string or blank.
- Every target in `depends_on`, `related`, and `broader` resolves to a valid page in `concepts/`.
- A concept with `root: true` declares no `depends_on` entries.
- The `depends_on` graph contains zero cycles, and every concept reaches at least one `root: true` concept through `depends_on`.

## Required Body Sections

Every canonical concept page copies `concepts/TEMPLATE.md` and presents seven level-2 sections in a fixed order:

1. `## Everyday Introduction`: Explains the concept in plain language with no undefined technical terms.
2. `## Prerequisites`: Lists every `depends_on` target as `[Title](id.qmd)` with its one-line summary and lists no other concept.
3. `## Formal Definition`: Uses only declared `depends_on` concepts, with a link for each one. A root concept gives an informal treatment and a citation instead.
4. `## Explanation`: Clarifies the definition and its parts in accordance with `STYLE.md` and `concepts/NOTATION.md`.
5. `## Examples`: States the rules of each example in `::: {#exm-...}` blocks and works at least one example completely.
6. `## Related Concepts`: Links only declared `related` targets as illustrations that never act as prerequisites.
7. `## References`: Cites sources from `sources/` and `references.bib` with `[@key]`, with a page number for any quoted definition.

## Shared Mathematical Notation

`concepts/NOTATION.md` fixes shared symbols across all canonical concept pages. A page can introduce extra symbols when its subject requires them, but it must never redefine an established symbol.

| Domain | Convention |
|---|---|
| Natural numbers | `ℕ = {0, 1, 2, ...}` (zero included), with successor `S(n)` for `n ∈ ℕ`. |
| Sets and pairs | Capital italic letters (`A`, `B`, `S`), set-builder `{x ∈ A : P(x)}`, empty set `∅`, subset `A ⊆ B`, ordered pair `(a, b)`, and product `A × B`. |
| Functions and operations | Function `f : A → B` with value `f(a)` and binary operation `* : S × S → S` with value `a * b`. |
| Equivalence relations | Relation `~` on `A`, equivalence class `[a]`, quotient set `A/~`, and relation as a subset of `A × A`. |
| Integers and rationals | Integers `ℤ` built from pairs of natural numbers and written `a - b`, and rationals `ℚ` built from pairs of integers and written `p/q` with `q ≠ 0`. |
| Fields | Tuple `(F, +, ·)` with additive identity `0`, multiplicative identity `1`, inverses `-a` and `a⁻¹` for `a ≠ 0`, and two-element field `𝔽₂`. |
| Vector spaces | Space `V` over `F`, bold vectors `u`, `v`, and zero vector `0`, italic scalars `a ∈ F`, juxtaposition `av`, and list spaces `Fⁿ` and `𝔽₂ⁿ`. |
| Combinations and bases | Finite sum `a₁v₁ + ... + aₖvₖ = Σ aᵢvᵢ`, `span(S)` with `span(∅) = {0}`, ordered basis `B = (b₁, ..., bₙ)`, `dim V`, coordinate vector `[v]_B ∈ Fⁿ`, and standard basis `(e₁, ..., eₙ)`. |

## Section Treatment Roles

Book sections in `volumes/*.yml` connect reading paths to canonical concepts through a `concepts:` list of `{id, role}` mappings. `CONCEPTS.md` and `web/src/lib/treatments.ts` define five controlled treatment roles.

| Role | Pedagogical Meaning |
|---|---|
| `introduces` | Gives the concept its first explanation in a reading path. |
| `formalizes` | Gives a more general or more rigorous treatment of the concept. |
| `applies` | Uses the concept inside a model, method, or worked example. |
| `reviews` | Recaps the concept without new material. |
| `assumes` | Requires prior knowledge of the concept from another reading path. |

```yaml
concepts:
  - id: vector
    role: introduces
```

Currently `volumes/interpretability-and-alignment.yml` declares one section treatment: section `ai-tokens-embeddings-and-the-unembedding` introduces `vector`. The Next.js web application (`web/src/lib/content.ts` and `web/src/lib/concept-map.ts`) reads section `concepts:` entries and draws them as treatment edges on `/concepts/map`. The Python loader and validator (`atlas/notes.py` and `atlas/check.py`) do not yet parse or validate `concepts:` entries on volume sections.
