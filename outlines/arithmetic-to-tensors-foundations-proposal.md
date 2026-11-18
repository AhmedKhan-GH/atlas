# Foundations of the Algebra book: a college-level proposal

Status: **proposal for user approval.** Nothing in `arithmetic-to-tensors-proposed.yml` has been changed. Ids are written without the `math-` prefix. "new" marks a section with no existing id. Chapter numbers below are those of the new front matter; every later chapter shifts down accordingly (the front shrinks from 27 chapters to 21).

The brief is a book for college students, built on sets. A number system is a set (the carrier) together with functions on it (the operations) and distinguished elements, and a structure is a tuple satisfying axioms: (ℕ, 0, S), (ℤ, +, ·, 0, 1), (𝔽, +, ·, 0, 1, ≤). Every number system is constructed from the one before it, and each construction is justified by a property of its predecessor.

## 1. Recommended flow

| Step | Content | What it needs, and why it comes here |
|---|---|---|
| 1 | **Logic**: propositions, connectives, quantifiers, truth tables, equivalence | Nothing but a metalanguage. Every later definition is a quantified statement. |
| 2 | **Proof methods without induction**: direct, contrapositive, cases, contradiction, existence and uniqueness, counterexample | Logic. Every later theorem uses these. |
| 3 | **Sets**: extension, specification (set-builder), subsets, union, intersection, difference, power set, ordered pair, Cartesian product | Logic. A carrier is a set; an operation lives on a product. |
| 4 | **Relations**: relation as a subset of A × B, equivalence relations, classes, quotient sets, partial and total orders, bounds and suprema | Sets and products. Quotients build ℤ, ℚ, ℤ/nℤ; suprema state completeness. |
| 5 | **Functions**: function as a set of ordered pairs, injective, surjective, bijective, composition, inverse, image, **binary operation** S × S → S | Relations. Operations are functions, so this precedes every algebraic structure. |
| 6 | **ℕ**: (ℕ, 0, S) by the Peano axioms; the induction principle as a proof template straight after them; recursion theorem; + and · as functions ℕ × ℕ → ℕ; their laws, cancellation, order, well-ordering | Functions (S is an injection, recursion defines functions). The induction axiom is stated for subsets, so step 3 is needed. Induction is a method that only exists once ℕ does, so it cannot sit in the proof chapter, and the laws of + and · are proved with it. |
| 7 | **Strong induction, finite sums and products** | Ch 6. Σ and Π are defined by recursion. |
| 8 | **Monoids, then groups**: (M, ·, e), powers aⁿ for n ∈ ℕ, cancellation, (G, ·, e), subgroups, homomorphisms, Sym(X) | Binary operations and ℕ. (ℕ, +, 0) and (ℕ, ·, 1) are the motivating monoids; powers aⁿ, n ∈ ℕ, are defined by recursion. Sym(X), the bijections of a set under composition, is a group that needs no number system. |
| 9 | **ℤ, "Integers and arithmetic"** (the id `whole-numbers-and-the-four-operations`, outline 1.1 today): the quotient of ℕ × ℕ by (a, b) ∼ (c, d) ⇔ a + d = c + b, with + and · well defined, the embedding ℕ → ℤ, and the tuple (ℤ, +, ·, 0, 1) | Equivalence classes and cancellation in ℕ, which is what makes ∼ transitive. (ℤ, +, 0) is the first abelian group met as a number system. |
| 10 | **Rings**: (R, +, ·), commutative rings, units, integral domains, ordered rings; ℤ is an ordered integral domain, not a field | Groups (for (R, +)) and monoids (for (R, ·)). Rules such as (−a)(−b) = ab become theorems. |
| 11 | **Divisibility in ℤ**: division algorithm, gcd, Euclid, Bézout, primes, unique factorisation | Well-ordering (ch 7) and the ring ℤ. |
| 12 | **Congruences and ℤ/nℤ** | Equivalence relations, divisibility. ℤ/nℤ is the first finite ring, and a field exactly when n is prime. |
| 13 | **Fields and ℚ**: field axioms, field of fractions of an integral domain, ℚ = Frac(ℤ), 𝔽₂, ℤ/pℤ | ℤ is an integral domain, so (a, b) ∼ (c, d) ⇔ ad = bc on ℤ × (ℤ∖{0}) is transitive (this is where cancellation is used). The general construction is stated once and reused for 𝔽(x). |
| 14 | **Ordered fields**; ℚ is Archimedean, dense, and not complete (no √2) | Fields and orders (step 4). |
| 15 | **ℝ**: Dedekind cuts (nonempty, proper, downward closed, no maximum, in ℚ); ordered-field operations on cuts; the least-upper-bound property; Archimedean property; nth roots | ℚ as an ordered field and suprema. Completeness is the least-upper-bound property, the form ε–δ analysis needs. |
| 16 | **ℂ**: ℝ × ℝ with (a, b)(c, d) = (ac − bd, ad + bc); a field, not orderable; conjugate and modulus | The field ℝ. The tower ℕ ⊂ ℤ ⊂ ℚ ⊂ ℝ ⊂ ℂ is recast as a chain of injective homomorphisms (the identifications are made precise here, once). |
| 17–21 | **Polynomials and equations** over a ring or field, factorisation, quadratics (over a field of characteristic ≠ 2 when the discriminant is a square in the field, so always over ℂ), sums and the binomial theorem in a commutative ring | Rings, fields, ℂ. R[x] is the ring of finitely supported sequences R-valued on ℕ. |

Two circularities in the present outline are removed. Induction (19.8) is currently taught before ℕ is defined, and "Integers" (1.1) uses negatives and fractions informally before proof or sets exist. In the new order the section called "Integers and arithmetic" (id `whole-numbers-and-the-four-operations`) is no longer outline 1.1: it follows the natural numbers, so its final number is that of ch 9 and depends on approval of this foundations part. Its title in the YAML is now "Natural numbers and arithmetic" and would revert to "Integers and arithmetic"; the id stays. Logic and sets come first because they are used without definition by every later section.

**Metalanguage.** Step 1 uses finite strings and "there exists" informally. This is stated once, in a remark, and is the standard (Halmos, Enderton) naive standpoint. Axiomatic set theory is the Set Theory book's job (section 4).

## 2. Skeleton replacing Parts I–IV

Part titles are in the YAML's style. **Surviving ids are named; every id of old chapters 1–27 (176 sections) appears exactly once, either here or in the cut list (2.2).**

### 2.1 New Parts I–IV

**Part I. Logic, sets and functions**

- **Ch 1 Propositional logic**: Propositions (`statements-connectives-and-quantifiers`); Negation, conjunction and disjunction (`negation-conjunction-and-disjunction`); Conditional statements (`conditional-statements`); Biconditionals and logical equivalence (`biconditionals-and-logical-equivalence`); Truth tables and tautologies (new).
- **Ch 2 Quantifiers and proof**: Predicates and variables (`algebraic-expressions`); Quantifiers (`quantifiers`); Negation of quantified statements (`negating-quantified-statements`); Direct proof (`direct-proof-and-proof-by-contrapositive`); Proof by contrapositive (`proof-by-contrapositive`); Proof by cases (`proof-by-cases`); Proof by contradiction (`proof-by-contradiction-and-existence-proofs`); Existence and uniqueness proofs (`existence-and-uniqueness-proofs`); Counterexamples (`counterexamples`).
- **Ch 3 Sets**: Sets and elements (`sets`); Set-builder notation (`set-builder-notation`); Subsets and equality of sets (`subsets`); Union, intersection and difference (`union-intersection-and-difference`); Complements and power sets (new); Proofs about sets (`proofs-about-sets`); Ordered pairs and Cartesian products (`ordered-pairs-and-cartesian-products`); Families of sets (new).
- **Ch 4 Relations**: Relations (new); Equivalence relations (`equivalence-relations`); Equivalence classes (`equivalence-classes`); Partitions and quotient sets (new); Partial and total orders (new); Bounds, suprema and infima (new).
- **Ch 5 Functions**: Functions, domain and range (`functions-domain-and-range`); Graphs of functions (`graphs-of-functions`); Injective functions (`one-to-one-and-onto-functions`); Surjective functions (`onto-functions`); Bijective functions (new); Composition of functions (`composition-of-functions`); Inverse functions (`inverse-functions`); Images and preimages (new); Binary operations (new).

**Part II. Natural numbers, groups and the integers**

- **Ch 6 Natural numbers**: The Peano axioms (new); Mathematical induction (`mathematical-induction`); The recursion theorem (new); Addition and multiplication of natural numbers (new); Commutativity and associativity (`the-commutative-associative-and-distributive-laws`); Distributivity (`the-distributive-law`); Additive and multiplicative identities (`zero-and-one`); Cancellation laws (new); Order on ℕ (new); The well-ordering principle (new).
- **Ch 7 Strong induction and finite sums**: Strong induction (`strong-induction`); Summation notation (`summation-notation`); Finite products (new); General associativity (new).
- **Ch 8 Monoids and groups**: Monoids (new); Powers in a monoid (`powers`); Laws of exponents (`laws-of-exponents`); Groups (new); Consequences of the group axioms (new); Subgroups (new); Group homomorphisms (new); Symmetric groups (new).
- **Ch 9 The integers**: Integers and arithmetic (`whole-numbers-and-the-four-operations`: ℤ = (ℕ × ℕ)/∼, + and · well defined, the embedding ℕ → ℤ, the tuple (ℤ, +, ·, 0, 1) and a proof that it is not a field); Negative integers and the number line (`negative-numbers-and-the-number-line`); The additive group of integers (`negation-and-subtraction`).
- **Ch 10 Rings**: Rings (new); Consequences of the ring axioms (`multiplying-and-dividing-negative-numbers`); Commutative rings and units (new); Integral domains (new); Ordered rings (new); Absolute value in an ordered ring (new, the first definition of |a|).
- **Ch 11 Divisibility**: Divisors and multiples (`factors-and-multiples`); Properties of divisibility (`properties-of-divisibility`); Division with remainder (`division-with-remainder`); The division algorithm (`the-division-algorithm`, the uniqueness statement; the two may merge); Greatest common divisor (`greatest-common-divisor-and-least-common-multiple`); Least common multiple (`least-common-multiple`); The Euclidean algorithm (`the-euclidean-algorithm`); Bézout's identity (`bezouts-identity`); Prime numbers (`prime-numbers`); Prime factorisation (`prime-factorisation`); The fundamental theorem of arithmetic (`unique-prime-factorisation`).
- **Ch 12 Congruences**: Congruence modulo n (`modular-arithmetic`); The integers modulo n (`the-integers-modulo-n`); Arithmetic modulo n (`arithmetic-modulo-n`); Modular inverses (`inverses-modulo-n`); The group of units modulo n (new).

**Part III. The rational, real and complex numbers**

- **Ch 13 Fields**: Fields (`fields`); Consequences of the field axioms (`consequences-of-the-field-laws`); Fields of fractions (new); The rational numbers (`fractions`); Fractions in lowest terms (`simplest-form-of-a-fraction`); Multiplying fractions (`multiplying-fractions`); Adding and subtracting fractions (`arithmetic-with-fractions`); Reciprocals and division (`reciprocals-and-division`); Integer powers in a group of units (`integer-exponents`); The field with two elements (`the-field-with-two-elements`); The integers modulo a prime (`the-integers-modulo-a-prime`).
- **Ch 14 Ordered fields**: Ordered fields (`ordered-fields`); Properties of inequalities (`algebraic-inequalities`); Comparing fractions (`comparing-fractions`); The Archimedean property and density of ℚ (new); Irrational numbers (`irrational-numbers-sets-and-intervals`, shown for √2 in ℚ).
- **Ch 15 The real numbers**: Dedekind cuts (new); The ordered field of real numbers (new); Completeness of the real numbers (`the-completeness-of-the-real-numbers`); Intervals (`intervals`); The real number line (`the-real-number-line`); Absolute value on ℝ (`absolute-value`, citing the ordered-ring definition of ch 10); Square roots (`square-roots`); Rational exponents (`rational-exponents-and-radicals`); The AM–GM inequality (`the-am-gm-and-cauchy-schwarz-inequalities`).
- **Ch 16 The complex numbers**: The complex numbers (`the-imaginary-unit`); Complex arithmetic (`complex-arithmetic`); The complex conjugate (`the-complex-conjugate`); The complex plane (`the-complex-plane`, with modulus); ℂ is not an ordered field (new); The tower of number systems (`the-number-systems`).

**Part IV. Polynomials and equations**

- **Ch 17 Polynomials**: Polynomials (`polynomials`); The polynomial ring R[x] (new); Polynomials in several variables (`polynomials-in-several-variables`); Polynomial division (`polynomial-division`); Polynomials over a field (`polynomials-over-a-field`); Fields of rational functions (`fields-of-rational-functions`).
- **Ch 18 Roots and factors**: The remainder theorem (`the-remainder-theorem`); The factor theorem (`roots-and-factors`); The rational root theorem (`the-rational-root-theorem`); Vieta's formulas (`vietas-formulas`); Irreducible polynomials (new); The fundamental theorem of algebra, statement only (`the-fundamental-theorem-of-algebra-and-nonreal-roots`); Complex roots of real polynomials (`nonreal-roots-of-real-polynomials`).
- **Ch 19 Equations**: Equations and solutions (`equations-and-solutions`, a solution set as the preimage of an element); Linear equations over a field (`linear-equations`); Factorisation of quadratic polynomials (`factoring-polynomials`); Solving quadratic equations by factorisation (`solving-quadratic-equations-by-factoring`); Completing the square (`completing-the-square`); The quadratic formula (`the-quadratic-formula`); The discriminant (`the-discriminant`); Quadratic inequalities (`quadratic-inequalities`).
- **Ch 20 Sums and the binomial theorem**: Sequences (`sequences`); Arithmetic sequences (`arithmetic-sequences`); Arithmetic series (`arithmetic-series`); Geometric sequences (`geometric-sequences-and-series`); Geometric sums (new, finite); Telescoping sums (`telescoping-sums-and-sums-of-powers`); Sums of powers (`sums-of-powers`); Pascal's triangle (`pascals-triangle`); The binomial theorem (`the-binomial-theorem`, stated in a commutative ring); Special products (`special-products`).
- **Ch 21 Real functions**: Piecewise functions (`piecewise-defined-functions`); Even and odd functions (`even-and-odd-functions`); Monotonic functions (`increasing-and-decreasing-functions`); Transformations of graphs (`transformations-of-graphs`).

Notes. (a) |a| is defined once, in ch 10 for any ordered ring; `absolute-value` in ch 15 cites it and adds the real-number facts (triangle inequality, |xy| = |x||y|). (b) `division-with-remainder` and `the-division-algorithm` overlap; ids are immutable, so keep both or merge into one note. (c) Infinite geometric series, real exponentials and their kin leave this part because they need limits (section 3).

### 2.2 Old Parts I–IV: moved and cut

**Moved to later parts** (the id survives in the new place):

| Id | New home | Reason |
|---|---|---|
| `exponential-functions`, `exponential-growth-and-decay`, `logarithms`, `laws-of-logarithms`, `the-number-e-and-natural-logarithms` | Part VI after power series | bˣ for real x needs completeness and limits |
| `geometric-series` | Part VI (series) | An infinite sum is a limit |
| `parabolas` | Part V, Curves in the plane (conics) | A conic is a zero set of a quadratic form |
| `rational-functions-and-asymptotes`, `graphs-of-rational-functions` | Part VI after limits | Asymptotes are limits |
| `decimals-place-value-and-rounding`, `fractions-as-decimals` | Part VI after series, as "Decimal expansions" | A decimal expansion is a series; repeating ⇔ rational |
| `scientific-notation-and-significant-figures`, `significant-figures`, `rounding-and-estimation` | Part XIV, "Floating-point numbers" | Floating-point systems are finite subsets of ℚ that violate the field axioms |
| `the-cartesian-plane`, `distance-and-midpoint` | Part VII (ℝⁿ, norms) | ℝ² = ℝ × ℝ is a product; distance is a norm |
| `slope`, `equations-of-a-line`, `parallel-and-perpendicular-lines` | Part VIII, lines and planes | Lines are affine subspaces; slope is a ratio of coordinates |
| `systems-of-linear-equations`, `substitution`, `elimination`, `inconsistent-and-dependent-systems`, `systems-in-three-unknowns` | Part X, Gaussian elimination | Same content as chapter 55 over a general field, so merge |
| `the-pythagorean-theorem` | Part VIII, inner product spaces | A theorem about orthogonal vectors, proved from the inner product |

**Cut as below college level, or already covered by an axiom or theorem:**

| Old chapter | Ids cut | Why |
|---|---|---|
| Ch 4 Decimals and percentages | `arithmetic-with-decimals`, `percentages`, `percent-change` | Consumer arithmetic. Decimal expansion survives as above. |
| Ch 5 Ratios, rates and units | `ratios-and-proportions`, `direct-and-inverse-proportion`, `rates`, `unit-conversion-and-dimensional-analysis`, `dimensional-analysis` | Applied. A ratio is an element of ℚ or a scalar multiple, both covered elsewhere. |
| Ch 6 | `simplifying-radicals` | Manipulation, not mathematics. |
| Ch 7 Angles and triangles | `angles`, `angles-in-triangles-and-polygons`, `similar-triangles`, `special-right-triangles` | Synthetic geometry. Angles are defined by the inner product (Part VIII) and radians analytically (Part V). |
| Ch 8 Area and volume | `perimeter-and-area`, `areas-of-triangles-and-parallelograms`, `circles`, `volume-and-surface-area`, `surface-area` | Area is defined by the integral (Part VI); volume by multiple integrals. |
| Ch 9 Descriptive statistics | `describing-data`, `variance-standard-deviation-and-covariance`, `covariance-and-correlation` | Belong in *Probability from Sampling to Inference*, which already has counting and conditional probability. |
| Ch 10 Counting and probability | `counting-by-cases`, `the-multiplication-principle`, `permutations-and-combinations`, `combinations`, `elementary-probability`, `combining-probabilities`, `expected-value` | Same book. Binomial coefficients stay (ch 20). |
| Ch 11 Algebraic expressions | `combining-like-terms`, `expanding-products`, `factoring-out-a-common-factor` | Instances of the distributive law in a ring. |
| Ch 12 Linear equations | `rearranging-formulas`, `modelling-with-linear-equations` | Applied word problems. |
| Ch 14 Inequalities | `linear-inequalities`, `compound-inequalities`, `equations-with-absolute-values`, `inequalities-with-absolute-values` | Solving sets by cases; exercises on ordered-field axioms and `absolute-value`. |
| Ch 15 | `regions-defined-by-inequalities` | Half-planes belong in convexity (Part XVI). |
| Ch 1 | `order-of-operations` | A notational convention. Replaced by "General associativity" inside the monoid chapter, which is the real statement (new section). |

Of the 176 old sections, 39 are cut, 25 move to later parts and 112 stay in Parts I–IV (checked by script: every id appears once; `absolute-value` is mentioned in a cut row only as a topic). With 38 new sections, the front goes from 176 sections in 27 chapters to 150 in 21, and the book from 584 to 558 sections, before the additions named in section 3.

## 3. Parts V–XVIII: changes in rigour and placement

**Part V, Trigonometry and curves.** Trigonometry cannot rest on "angle" taken as primitive. Define sin and cos analytically (by power series, or by the inverse of an integral) and define π as twice the least positive zero of cos, as Rudin does. Then radian measure, periodicity, the addition formulas and the unit circle are theorems. Consequences: move `radian-measure`, `the-trigonometric-functions`, the graphs and inverse functions to follow Part VI's power series; identities and sinusoids follow. `Right-triangle trigonometry` and `the-law-of-cosines` become corollaries of the dot product (ch 46). `the-law-of-sines` and `the-area-of-a-triangle` are cut or merged into the cross product (Part VIII). Conics are kept as zero sets of quadratic forms (Part XVII). Polar form of ℂ (ch 32) goes with Euler's formula.

**Part VI, Calculus of one variable.** This is real analysis in the order Rudin, Abbott and Spivak use.

1. Sequences and ε–N limits first (old ch 38 moves to the head of the part): add Cauchy sequences, monotone convergence, Bolzano–Weierstrass (new).
2. Limits of functions by ε–δ, continuity (`the-precise-definition-of-a-limit` becomes the definition, not an aside; the "intuitive" `limits` section and `average-and-instantaneous-rates-of-change` become motivation inside it).
3. Add: open and closed sets and compactness of [a, b] (Heine–Borel), proofs of the intermediate value and extreme value theorems from completeness, uniform continuity (all new sections).
4. Derivative as a limit; the mean value theorem proved from the extreme value theorem.
5. Integral by Darboux sums over partitions (sup and inf, so completeness again), integrability of continuous and monotone functions, then the fundamental theorem.
6. Series, uniform convergence, power series with radius of convergence; define exp, sin, cos, then log, then real powers bˣ = exp(x ln b).

Cut or move to applied books: `related-rates`, `optimisation` (word problems), `newtons-method` (to Part XIV, where it is analysed), `volumes-of-solids` and `arc-length` (to multiple integrals and curves), `integration-by-partial-fractions` stays (uses ch 17–18). A proof of the fundamental theorem of algebra (via the minimum modulus argument, needing compactness) is added at the end of the part.

**Part VII, Vectors and vector spaces.** The vector-space axioms for (V, +, ·) over a general field 𝔽 (`42.1`) should come first, with 𝔽ⁿ = functions {1, …, n} → 𝔽 as the leading example. The arrow chapter (40) becomes a section of examples for 𝔽 = ℝ, so a vector is never defined as "a quantity with magnitude and direction". This is the largest change in this part and conflicts with the drafted notes and with STYLE.md (see decision 4). Bases and dimension (41, 45) follow subspaces (44). Norms (43) are restricted to 𝔽 ∈ {ℝ, ℂ}, because they need an absolute value. Field-dependent steps (for example "2 ≠ 0") are flagged as needing characteristic ≠ 2.

**Part VIII, Inner products.** Only over ℝ and ℂ. The cross product is restricted to ℝ³ and defined as the vector satisfying ⟨u × v, w⟩ = det[u v w], which requires the determinant (so move it after Part X ch 58, or state it as a definition and prove properties later). Lines and planes receive the ids moved from old Part II.

**Part IX, Matrices.** Keep the definition of a matrix as a function {1, …, m} × {1, …, n} → 𝔽; state results over 𝔽, not ℝ.

**Part X, Linear systems.** Gaussian elimination over a field (`elimination` ids merged here). The determinant (58.3) should be defined as the unique alternating multilinear form with det I = 1 or by the Leibniz formula over Sₙ, using the symmetric group (ch 8). Add, at the head of ch 58: "Transpositions and the sign of a permutation" (new, a homomorphism Sₙ → ({1, −1}, ·), placed here because it needs ℤ) and "Existence and uniqueness of the determinant" (new).

**Part XI–XII, Orthogonality, eigenvalues.** Eigenvalues should be defined for operators on a finite-dimensional space over 𝔽, with existence stated over an algebraically closed field (ℂ). This relies on the fundamental theorem of algebra, which is proved in Part VI, so it can be cited. The spectral theorem is stated for ℝ (symmetric) and ℂ (normal) separately.

**Part XIII, Linear operators.** `Polynomials of operators` and the Jordan form use that 𝔽[x] is a Euclidean domain and hence a principal ideal domain: add "Ideals of 𝔽[x]" (new), stating this, before the minimal polynomial. `73.1` (Group) is deleted; Part XIII cites ch 8 and treats O(n), SO(n) as subgroups of GL(n).

**Part XIV, Numerical linear algebra.** Open with "Floating-point numbers" (new, with the scientific-notation ids moved from old ch 4): a finite subset of ℚ that is not closed under + and fails associativity, which gives the motivation for conditioning.

**Part XV, Multivariable calculus.** Add a first chapter on limits in normed spaces (open sets, completeness and compactness of ℝⁿ, equivalence of norms), so that `limits-and-continuity-in-several-variables` rests on definitions rather than the one-variable picture. Define the derivative as a linear map (Fréchet); add "Contraction mapping theorem" (new, needs completeness of ℝⁿ) and prove the implicit function theorem with it, or state it without proof (decision 6). Multiple integrals: Fubini for continuous functions on rectangles; change of variables stated.

**Part XVI, Matrix calculus and optimisation.** Existence of minimisers by compactness (Weierstrass); convexity is stated for sets and functions on a real vector space.

**Part XVII, Duality.** Quotient spaces cite the quotient construction of ch 4; add the isomorphism theorems for vector spaces (new). Add "Free vector spaces" (new), the vector space of finitely supported functions on a set, because the tensor product is built from it.

**Part XVIII, Tensors.** Define the tensor product by its universal property (existence by construction, uniqueness up to isomorphism), then identify tensors with multilinear maps. Over a general field 𝔽; symmetric and alternating tensors need characteristic ≠ 2 only where stated.

## 4. Relationship with the Set Theory book

`volumes/set-theory.yml` ("Set Theory from Proofs to Incompleteness") has Logic and proof (reading and writing, statements and quantifiers, methods of proof, induction and recursion), Sets, relations and functions, Partial orders, Number systems and countability (natural numbers, ℤ, ℚ, ordered fields, Dedekind cuts, completeness, countable and uncountable sets), then Ordinals, cardinals and choice. Its front and the new Algebra front would be near copies. **One home per concept** (STYLE: "define once"):

| Topic | Home | Other book |
|---|---|---|
| Informal logic, quantifiers, proof methods, induction | Algebra Parts I, II | Set Theory begins "from the axioms", and cites these |
| Naive sets, relations, functions, orders | Algebra Part I | Set Theory keeps only what needs axioms: extension, specification and Russell's paradox, Kuratowski pairs, images of families, choice |
| ℕ (Peano), ℤ, ℚ, ordered fields, ℝ by Dedekind cuts, ℂ | Algebra Parts II–III | Set Theory shows these are definable *inside* ZF: the axiom of infinity, von Neumann ω as a model of the Peano axioms, a short remark that ℤ, ℚ, ℝ are sets of equivalence classes and cuts, with no re-proof |
| Groups, rings, fields | Algebra | Not repeated |
| Finite and infinite sets, countability, Cantor, Schröder–Bernstein, ordinals, cardinals, choice | Set Theory | Algebra cites only "ℕ is infinite" |
| Formal first-order logic, models, incompleteness | Set Theory | Algebra does not enter |

The Set Theory chapters to thin or remove are: "Reading and writing mathematics", "Statements and quantifiers", "Methods of proof", "Induction and recursion", "Sets and the first axioms" (keep only Russell and specification), "Relations", "Functions", and the "Integers, rationals and real numbers" chapter, except its `the-axiom-of-infinity` and `the-peano-axioms` entries (the latter becomes "ω satisfies the Peano axioms"). Any edit to `set-theory.yml` is outside this proposal.

Cross-references: the tome turns a link to a note in another volume into bare text (`links_to_refs`), so a cross-book dependency reads "see the Algebra book, Peano axioms", not a hyperlink. The Set Theory preface should state the Algebra book (Parts I–III) as a prerequisite or recommend it.

**Alternative:** the Algebra book assumes the Set Theory book's Parts I–IV as a prerequisite. This is shorter but breaks "the books are linear: a reader with no prior experience starts at the beginning".

## 5. Open decisions

1. **Ownership of the foundations.** Recommended: the Algebra book owns logic through ℂ and the Set Theory book owns the axiomatic layer (section 4). Alternatives: duplicate with different depth, or require Set Theory first.
2. **ℝ by Dedekind cuts or Cauchy sequences.** Recommended Dedekind: it matches the Set Theory book and gives the least-upper-bound property directly. Cauchy sequences generalise to metric completion and ℝⁿ, but need the quotient by null sequences and an extra step to get suprema.
3. **Existence of ℕ.** The Algebra book can postulate "a Peano system exists" (Dedekind's theorem makes it unique up to isomorphism) and leave the von Neumann model to the Set Theory book, or include the von Neumann construction and the axiom of infinity. Recommended: postulate, and cite.
4. **Vector spaces abstract first.** Recommended for college level. It changes STYLE.md's "Concrete before abstract, without loss of rigour", whose own wording already says that a kind is defined by its operations, so the change is one of order, not of principle. It also reorders the split of the two drafted notes, `notes/math-vector-arithmetic.qmd` (19.1) and `notes/math-magnitude-and-direction.qmd` (19.2), into 20 sections across chapters 40–46: 42.1 would move ahead of chapter 40, and the arrow sections 40.2–40.5 would become examples. Alternative: keep arrows first and move only 42.1 to follow the standard basis.
5. **Trigonometry after power series.** Recommended (rigorous) but it moves Part V after Part VI's series, and the scientific and engineering reader meets sin and cos later. Alternative: keep Part V where it is and state it as geometric with a remark that definitions come later; this fails the "nothing used before defined" rule.
6. **How much analysis to prove.** Proofs of the implicit function theorem, the fundamental theorem of algebra, Fubini and change of variables lengthen the book. Recommended: prove FTA, implicit function theorem for the contraction case, and state the integration theorems.
7. **Geometry.** Recommended: cut synthetic geometry entirely (2.2). Alternative: a short chapter on Euclidean ℝ² and ℝ³ through the inner product, which Part VIII already is.
8. **Statistics, counting and probability** (old chapters 9–10) are cut on the assumption that *Probability from Sampling to Inference* covers them. This should be verified before approval.
9. **Sources.** The volume's `sources` are Art of Problem Solving texts, which are below college level. Proposed replacements by part: Halmos, *Naive Set Theory*; Enderton, *Elements of Set Theory*; Landau, *Foundations of Analysis*; Artin, *Algebra*; Rudin, *Principles of Mathematical Analysis*; Abbott, *Understanding Analysis*; Axler, *Linear Algebra Done Right*; Hoffman and Kunze, *Linear Algebra*; Spivak, *Calculus*. AoPS *Number Theory* can stay for Part II ch 11–12.
10. **Groups before or after ℤ.** Recommended before, with Sym(X) as the example, so that ℤ's addition is shown to be a group at once. Alternative: ℤ first, then groups with (ℤ, +) as the lead example. This changes only ch 8–9.
11. **Home of "commutative ring", "zero divisor", "integral domain", "multiplicative inverse" and "ordered commutative ring".** The drafted "Integers and arithmetic" note (ch 9) defines these for ℤ, while ch 10 above lists rings, integral domains and ordered rings as new sections. Recommended (a): ch 9 is the home of the terms, and ch 10 generalises from ℤ to an arbitrary (R, +, ·), citing the ℤ definitions and adding only what is new (the general ring axioms, units, the ring of polynomials as a second example). The reason is STYLE.md's "Concrete before abstract, without loss of rigour": ℤ is the first ring the reader sees, and the definition reads best against one example that is already proved. Alternative (b): trim the note to the proofs of the laws for ℤ and name the structures in ch 10; this keeps the abstract definitions together but leaves ch 9 without the terms its own results use (ℤ is an integral domain, not a field).
