# Rationale for the proposed outline

The proposed outline has 18 parts, 93 chapters and 584 sections. All 289 existing ids are kept, and 295 sections are new. The file `proposed-outline.yml` uses the same schema as the current volume and parses with the same YAML loader.

## Principles

- **One idea per section.** Each section holds one definition, one theorem or one method, so a reader can finish it in one sitting. A drafted note that holds several ideas becomes several sections.
- **Define once, extend by citation.** Every structure has one home section. A later section that widens a definition, such as from the plane to Rⁿ or from R to any field, cites the home section and adds only the new case.
- **Structures as tuples.** The field (F, +, ·), the vector space (V, +, ·) over F, the normed space (V, ‖·‖), the inner product space (V, ⟨·,·⟩) and the group (G, ·) each have a separate defining section.
- **Prerequisites first.** Proof comes in Part III, fields in Part IV and the vector-space definition in Part VII, so no section has to define something outside its own topic.
- **Concrete first.** Each part opens with computation. Arrows come before vector spaces, transformations of the plane before linear maps, and 2×2 determinants before the general determinant.
- **One pass through linear algebra.** Old Part X, Axler's proof-based pass, is merged into the place where each idea is first needed. Eigenvalues, adjoints, the spectral theorem and the trace are therefore defined once, for operators, with matrices as the first examples.

## The five largest changes

1. **Proof moves to Part III**, after the algebra it needs. It covers logic, proof techniques including induction, and proved divisibility and congruence, which produce Zₙ.
2. **Fields get their own chapter (27)**, after the complex numbers. It covers Q, R and C, the field with two elements, Zₚ, F[x], R(x), ordered fields and completeness.
3. **Calculus of one variable now comes before vectors.** The linear algebra then runs as one unbroken block, and function spaces, the derivative and the integral serve as examples from the start.
4. **Drafts 19.1 and 19.2 split into 20 sections** across chapters 40 to 46. The vector-space definition (42.1) comes before the norm definition (43.3), as both drafts already require.
5. **The new chapters planned on 15 November are placed.** They are Matrices of graphs (59), Partitioned systems and tearing (60), the numerical linear algebra part (XIV), Functions of matrices (72) and Rotations and rigid motions (73). Inner products and norms of tensors (90.6) is added before the tensor decompositions.

## Define-once map

| Structure | Defined in | Cited by (examples) |
|---|---|---|
| Set, set-builder notation | 13.1, 13.2 | 13.4, 22.1, 42.1 |
| Cartesian product, lists | 13.6 | 15.1, 42.2 |
| Proof, induction | 19.1–19.9 | throughout |
| Function, injective, surjective, inverse | 22.1, 22.8–22.10 | 49.2, 49.7, 58.2 |
| Equivalence relation and class | 21.4, 21.5 | 21.6, 87.2 |
| Field (F, +, ·) | 27.2 | 27.4–27.9, 42.1 |
| Vector, linear combination | 40.2, 40.6 | 41.1, 45.1 |
| Basis, components | 41.1 | 45.4 (criterion), 49.8, 50.4 |
| Vector space (V, +, ·) over F | 42.1 | 42.2–42.7, 44.1, 49.2 |
| Norm, normed space, p-norms, Minkowski distance | 43.3 | 46.4, 48.3 (induced norm), 54.3 (Frobenius), 68.3 (operator norms), 90.6 |
| Subspace, direct sum | 44.1, 44.5 | 49.5, 61.6 |
| Span, independence, dimension | 45.1, 45.2, 45.6 | 55.7, 56.3 |
| Dot product | 46.1 | 46.2, 48.1 |
| Angle between vectors | 46.2 (plane and space), 46.4 (Rⁿ) | 48.4 (inner product spaces), 54.1 (matrices) |
| Inner product (V, ⟨·,·⟩), real and complex | 48.1 | 54.1, 61.1, 90.6 |
| Linear map, linear functional, operator | 49.2 | 50.4, 62.3, 64.1, 88.1 |
| Null space, range, rank | 49.5, 49.6 | 56.1–56.3 |
| Matrix, as a function on an index set | 50.1 | 52.1, 53.1 |
| Inverse matrix, similarity | 50.7, 50.9 | 57.2, 65.1 |
| Trace | 54.2, 54.5 (operator) | 64.4 |
| Determinant | 58.3, 58.9 (operator) | 64.4, 80.8, 92.4 |
| Graph and Laplacian | 59.1, 59.4 | 60.4, 69.5 |
| Orthogonal complement, adjoint | 61.6, 62.4 | 66.1, 83.3 |
| Eigenvalue, invariant subspace | 64.1, 64.3 | 65.1, 70.3 |
| Quadratic form, positive definite | 66.3, 66.5 | 79.4, 89.4 |
| Group (G, ·) | 73.1 | 73.2 |
| Dual space, bilinear form, tensor product | 88.1, 89.1, 90.2 | 91.1, 92.1 |

## Old chapters to new

| Old | New | Old | New | Old | New |
|---|---|---|---|---|---|
| 1 | 1, 3 | 21 | 32, 39 | 41 | 78, 79 |
| 2 | 2, 21 | 22 | 33 | 42 | 80 |
| 3 | 3, 4 | 23 | 34 | 43 | 81 |
| 4 | 5 | 24 | 35 | 44 | 82 |
| 5 | 6 | 25 | 36, 37 | 45 | 83 |
| 6 | 7, 8 | 26 | 38, 39 | 46 | 79 |
| 7 | 9, 10 | 27 | 40, 42, 46 | 47 | 79, 84–86 |
| 8 | 6, 11, 12, 14 | 28 | 49, 50 | 48 | 13, 18, 19, 21, 22 |
| 9 | 15 | 29 | 51 | 49 | 42, 44, 45 |
| 10 | 16 | 30 | 52 | 50 | 49, 50 |
| 11 | 17 | 31 | 53 | 51 | 64, 65, 70 |
| 12 | 22 | 32 | 54 | 52 | 48, 61, 62 |
| 13 | 23 | 33 | 45, 55 | 53 | 66–68 |
| 14 | 24 | 34 | 50, 57 | 54 | 70, 71 |
| 15 | 11, 19, 25 | 35 | 58 | 55 | 50, 54, 58, 68 |
| 16 | 14, 24, 31 | 36 | 44, 49, 50, 56 | 56 | 88 |
| 17 | 26 | 37 | 61–63 | 57 | 89 |
| 18 | 28, 29 | 38 | 64, 65, 69, 72, 76 | 58 | 90–92 |
| 19 | 31, 41, 43, 46, 47 | 39 | 66 | 59 | 93 |
| 20 | 49, 50, 58 | 40 | 68 | | |

The mapping for each section follows from its id, which is unchanged.

## Where drafts 19.1 and 19.2 go

| Draft material | New section |
|---|---|
| The plane R² and space R³, and the z-axis | 40.1 Coordinates in space |
| Introduction, definition of a vector, Stewart quotation, notation | 40.2 Vectors |
| Adding vectors | 40.3 Vector addition |
| Scaling and subtracting vectors | 40.4 Scalar multiples and subtraction |
| The eight laws and closure | 40.5 The laws of vector arithmetic |
| Linear combinations; exercises on linear combinations and on medians | 40.6 Linear combinations |
| Definitions of basis and components, column notation | 41.1 Bases and components |
| Standard basis and figure | 41.2 The standard basis |
| Arithmetic in components and the worked example; exercises on components and on steps between points | 41.3 Vector arithmetic in components (keeps `math-vector-arithmetic`) |
| Changing the basis (city blocks) | 41.4 Change of basis |
| Vector-space definition, closure discussion, table of example spaces | 42.1 Vector spaces |
| R⁴ and the bit vectors F₂ⁿ | 42.2 The spaces Fⁿ |
| Functions are vectors; exercise (b) on functions | 42.3 Function spaces |
| Polynomials are vectors; exercises (a) and (c) on polynomials | 42.4 Polynomial spaces |
| Complex numbers are vectors; C over R and over C | 42.5 Changing the field of scalars |
| R⁺ as a non-example; growth factors | 42.6 Positive numbers as a vector space |
| Exercise on consequences of the eight laws | 42.7 Consequences of the vector space laws |
| Sinusoids | 44.3 Sinusoids of one frequency |
| Magic squares | 44.4 Magic squares |
| Field definition, table, proof that a · 0 = 0 | 27.2 Fields |
| The field of bits | 27.4 The field with two elements |
| Rational functions; the remark on modules | 27.7 Fields of rational functions |
| 19.2: magnitude from components, distance between points | 43.1 Magnitude (keeps `math-magnitude-and-direction`) |
| 19.2: properties and the triangle inequality | 43.2 Properties of magnitude |
| 19.2: the norms subsection | 43.3 Norms |
| 19.2: unit vectors | 43.4 Unit vectors |
| 19.2: direction angles, aircraft and bracket examples | 43.5 Direction angles in the plane |

## Sources

- **AX moves to Axler's 4th edition (2024).** It is a free open-access download, as decided on 15 November. The 2nd-edition PDF in `sources/` should be replaced.
- **Owned in Eagle, to copy into `sources/`:**
  - NT: Crawford, *Introduction to Number Theory*, 2nd ed.
  - CP: Patrick, *Introduction to Counting & Probability*. The 1st edition is owned, and its numbering matches the 2nd.
  - GE: Rusczyk, *Introduction to Geometry*, 2nd ed.
  - WR: Wright and Recht.
  - BV: Boyd and Vandenberghe.
  - NW: Nocedal and Wright, 2nd ed.
- **Free:**
  - SP: Spielman. It is cited without chapter numbers, which still need checking.
  - DB: Dörfler and Bullo (2013).
  - GY: Gray.
  - HMT: Halko, Martinsson and Tropp (2011).
  - LP: Lynch and Park.
- **To buy:**
  - TB: Trefethen and Bau, 25th anniversary ed. It is the standard teaching text for conditioning, stability and the eigenvalue algorithms.
  - BK: Ballard and Kolda (2025). It is the only full text on CP, Tucker and tensor-train decompositions.
  - ME: Meyer, 2nd ed. (2023). It covers Perron–Frobenius and electrical networks. Its section numbers were not available, so it is cited by chapter.
  - HJ: Horn and Johnson, 2nd ed. It is the reference for the Schur complement, Gershgorin discs, Courant–Fischer and Sylvester's law of inertia.
  - HI: Higham, *Functions of Matrices*. It is the authority on the matrix exponential and on functions of matrices.
  - HH: Hubbard and Hubbard, 5th ed. It treats the derivative as a linear map and proves the implicit function theorem.
  - HZ: Hartley and Zisserman, 2nd ed. It covers homogeneous coordinates and projective transformations.
  - KD and KT: Kron's *Diakoptics* and *Tensor Analysis of Networks*, as used copies. They are the primary sources for 60.5 and 91.3.

## Open questions

1. Is it acceptable to move calculus of one variable ahead of vectors, so that 19.1 and 19.2 become chapters 40 to 43?
2. Should old Part X be folded into one pass, as proposed, or kept as a separate proof-based part? Keeping it would bring back duplicate definitions.
3. Should all five chapters planned on 15 November go in, including projective transformations (73.6)?
4. The fundamental theorem of algebra (26.5) is stated without proof. Should a proof be added after calculus?
5. Section 71.6, Operators on real vector spaces, has no section in Axler's 4th edition. It is now sourced to Roman. Should it be kept, or folded into 71.5?
6. Cauchy–Schwarz appears twice: for the dot product (46.3) and in inner product spaces (48.2, which adds the complex case). Is that acceptable?
7. Probability stops at expected value (10.7). Is that enough for Markov chains (69) and stochastic gradient descent (85.5)?
