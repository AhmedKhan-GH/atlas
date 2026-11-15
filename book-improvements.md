# Book improvements

This page records two pieces of planned work on the Atlas books: a review of every book's sources on merit, and new chapters for the Algebra book. Both were decided on 15 November 2026. Neither has been applied to the volume files yet.

## The rule

Every book's spine and sources are chosen on merit alone: the book that makes the best Atlas book, whether or not it is free or already owned. Free texts are used where they really are the best. Each source is marked as owned, free or to buy, with its edition and ISBN.

## The source review

One reviewer judged each book, with readers gathering contents pages, editions, ISBNs, course syllabi and library holdings. Every book keeps its spine. Most books change a large share of their secondary sources, and no part or chapter moves.

| Book | Verdict | Books to buy | Lessons to re-cite |
|---|---|---|---|
| RTL Design from Gates to Systems | Keep Chu (2018). Add Dally and Harting and *RISC-V System-on-Chip Design*. Use IEEE 1800-2023 as the language authority and Vasudevan's *Practical UVM* for UVM. Drop Chu's 2008 Verilog book. | 6 | 174 of 316 |
| VLSI Design from Transistors to Tapeout | Keep Baker. Add Razavi for analog. Replace Rabaey with Weste and Harris. Add Kahng for physical design. | 5 | 215 of 348 |
| Algebra from Arithmetic to Tensors | Keep the AoPS, Lay and Axler chain. Move Axler to the 4th edition. Source optimisation from Wright and Recht, Boyd and Vandenberghe, and Nocedal and Wright. Add Ballard and Kolda for tensors. | 7 | 118 of 289 |
| Probability from Sampling to Inference | Keep DeGroot and Schervish. Grimmett and Stirzaker replace Yates and Goodman and Resnick. Add Agresti and Ding. | 5 | about 155 of 343 |
| Set Theory from Proofs to Incompleteness | Enderton leads Parts II to V, Marker's *Invitation* leads model theory, and Kozen replaces Erickson's notes for automata. | 8 | 172 of 412 |
| Algorithms from Euclid to Satisfiability | Keep TAOCP, using the published Volumes 4A and 4B rather than Knuth's drafts. CLRS is the co-spine for Parts IX to XIV. Vanderbei and Ahuja, Magnanti and Orlin replace the lecture notes for linear programming and flows. | 11 | 47 of 373, plus 70 to check |
| Interpretability from Circuits to Safety | Keep the papers. Anchor Part X on Lambert's *RLHF* and chapter 1 on Bishop and Bishop. Add Pearl for the causal definitions. | 5 | 103 of 391 |

The five purchases that help the shelf most are TAOCP Volumes 4A and 4B, Razavi, Marker's *Invitation*, Grimmett and Stirzaker, and Lambert.

Files in the library that are not what their names say:

- The Eagle files labelled "TAOCP Vol4A 1E" and "Vol4B 1E" are Knuth's pre-publication drafts.
- The AoPS "Precalculus 2E" is a 2009 first printing.
- The file labelled "Cover InformationTheory 2E" is the 1991 first edition.
- Kahng's *VLSI Physical Design* is owned, filed under its ISBN.

### Decisions still open

1. **Set Theory, Parts I and II.** Should Velleman replace Rosen? These are chapters the earlier notes say should stay as they are.
2. **Algebra, lesson 54.4.** Axler's 4th edition has no section on operators on real vector spaces. Re-source the lesson to Axler 4, 7B and Roman 10, or fold it into 54.3.
3. **VLSI, chapter 31.** Add one lesson on amplifier frequency response from Razavi chapter 6. It would be the review's only structural change.
4. **Interpretability.** Should each lesson cite its own sources with chapter or section pointers, instead of repeating its chapter's full list?
5. **IEEE standards.** IEEE 1800-2023 and 1800.2-2020 are free through the IEEE GET Program, but only with an IEEE account.

### Applying the review

The changes that use owned or free books can be applied now: Dally and Harting, Weste and Harris, Kahng, Axler's 4th edition, the optimisation books, and Bishop and Bishop. The rest waits for the purchased books, because their section numbers must be read from them.

## Additions to the Algebra book

The Algebra book has no partitioned or structured matrices, no matrices of graphs, no numerical linear algebra, no matrix exponential and no geometry of transformations. Diakoptics, Gabriel Kron's method of tearing a large system into parts, solving them separately and reconnecting them, is built from these pieces and is missing too. Five chapters fill the gap.

| New chapter | Placement | Contents |
|---|---|---|
| Partitioned systems and tearing | After LU and inverses | Block matrices, the Schur complement, the Woodbury identity, Toeplitz and circulant matrices, sparse matrices, Kron reduction, diakoptics |
| Matrices of graphs | After eigenvalues | Incidence matrices, graph Laplacians, Markov chains, Perron–Frobenius |
| Numerical linear algebra | A new part after the decompositions | Floating point, conditioning and stability, QR and the eigenvalue and SVD algorithms, Krylov solvers and conjugate gradient, randomised methods |
| The matrix exponential | After the Jordan form | Functions of a matrix, solving x′ = Ax, stability of linear systems |
| Geometry of transformations | In the vectors and matrices part | Homogeneous coordinates, projective geometry, rotations and quaternions, SO(3) and SE(3) as matrix groups |

The tensors part also gains Kron's network transformation, Z′ = CᵀZC, as a worked example of a tensor defined by how it transforms.

### The boundary with the Analysis book

Finite-dimensional, exact or computational matrix work belongs to Algebra. Limits, convergence, infinite dimensions and smoothness belong to the planned Analysis book, whose research is under way. So Algebra computes the matrix exponential, and Analysis proves the theory of differential equations that uses it. Algebra treats SO(3) and SE(3) as matrices, and Analysis treats them as Lie groups. Operators on Hilbert spaces belong to Analysis.

### Sources for the new chapters

| Chapter | Main source | Supporting sources |
|---|---|---|
| Partitioned systems and tearing | Meyer, *Matrix Analysis and Applied Linear Algebra*, 2nd ed. (SIAM, 2023) | Golub and Van Loan, 4th ed. (owned); Horn and Johnson, *Matrix Analysis*, 2nd ed.; Gray, *Toeplitz and Circulant Matrices* (free); Dörfler and Bullo, "Kron reduction of graphs with applications to electrical networks" (2013, free); Kron, *Diakoptics* (1963); Happ, *Diakoptics and Networks* (1971) |
| Matrices of graphs | Meyer, chapter 8 | Spielman, *Spectral and Algebraic Graph Theory* (free); Bapat, *Graphs and Matrices* (optional) |
| Numerical linear algebra | Trefethen and Bau, *Numerical Linear Algebra*, 25th anniversary ed. (SIAM, 2022) | Golub and Van Loan (owned); Saad, *Iterative Methods for Sparse Linear Systems*, 2nd ed. (free); Higham, *Accuracy and Stability of Numerical Algorithms* (optional); Halko, Martinsson and Tropp (2011, free) |
| The matrix exponential | Higham, *Functions of Matrices* (SIAM, 2008) | Moler and Van Loan, "Nineteen dubious ways to compute the exponential of a matrix, twenty-five years later" (2003, free); Hirsch, Smale and Devaney (shared with the Analysis book); Axler and Roman (owned) |
| Geometry of transformations | Lynch and Park, *Modern Robotics* (free) | Hartley and Zisserman, *Multiple View Geometry in Computer Vision*, 2nd ed.; Vince, *Quaternions for Computer Graphics* |

Kron's *Tensor Analysis of Networks* (1939) supplies the worked example in the tensors part.

To buy, in priority order:

1. Meyer.
2. Trefethen and Bau. The source review already lists it.
3. Higham, *Functions of Matrices*.
4. Hartley and Zisserman.
5. Horn and Johnson.
6. Vince.
7. Kron's *Diakoptics*, Happ, and Kron's *Tensor Analysis of Networks*, as used copies.

These are a first judgment. A research pass places the chapters and confirms a section-level citation for every lesson before the chapters are written into the volume.

## Books to buy for the source review

Every purchase the review recommends, by book, ranked within each book by how much it improves that book. Where an ISBN's binding or a year is unconfirmed, the row says so; check it before ordering.

### RTL Design from Gates to Systems (verilog-systemverilog)

| Rank | Author | Title | Edition | Year | ISBN-13 | Why it is the best choice | Owned |
|---|---|---|---|---|---|---|---|
| 2 | David Harris, James Stine, Sarah Harris and Rose Thompson | *RISC-V System-on-Chip Design* | 1st | 2026 | 978-0-323-99498-9 (from Elsevier's purchase link; binding not labelled) | It is the only textbook that builds a complete SystemVerilog RISC-V SoC with privileged operations, a bus, caches, a timer, an interrupt controller and peripherals. Get the eBook or keep companion-site access, because chapters 20 to 23 are online only. | No |
| 4 | Srivatsa Vasudevan | *Practical UVM: Step by Step with IEEE 1800.2* | IEEE 1800.2 edition | 2020 | 978-0-9977896-1-4 | It is the only book-length UVM text written against IEEE 1800.2. It replaces a 2010 guide whose register chapter teaches an abandoned package. | No |
| 6 | Erik Seligman, Tom Schubert and M V Achutha Kiran Kumar | *Formal Verification: An Essential Toolkit for Modern VLSI Design* | 2nd | 2023 | 978-0-323-95612-3 | It is the standard practical text on formal property verification, in its current edition. | No |
| 7 | Eduard Cerny, Surrendra Dudani, John Havlicek and Dmitry Korchemny | *SVA: The Power of Assertions in SystemVerilog* | 2nd | 2015 | 978-3-319-07138-1 | It updates the most rigorous assertions text, already cited, to IEEE 1800-2012 and adds simulation semantics. | `atlas/sources` has the 1st edition (2010) only |
| 8 | Ray Salemi | *Python for RTL Verification* | 1st | 2022 | 979-8-58-233814-7 | It is the only book on cocotb and pyuvm, written by pyuvm's author. | No (Eagle has his *UVM Primer* only) |
| 9 | Sridhar Gangadharan and Sanjay Churiwala | *Constraining Designs for Synthesis and Timing Analysis* | 1st | 2013 | 978-1-4614-3268-5 | It is the standard text on writing timing constraints in SDC, with a chapter on Xilinx's XDC. | No |

Rank 1 (Dally and Harting) is already owned, and rank 3 (IEEE 1800-2023) and rank 5 (Cummings's papers) are free.

### VLSI Design from Transistors to Tapeout (chip-design)

| Rank | Author | Title | Edition | Year | ISBN-13 | Why it is the best choice | Owned |
|---|---|---|---|---|---|---|---|
| 1 | Behzad Razavi | *Design of Analog CMOS Integrated Circuits* | 2nd | 2017 | 978-0-07-252493-2 (US); international edition 978-1-259-25509-0 | It is the clearest rigorous CMOS analog text, with its own chapters on frequency response, noise, feedback, stability and bandgaps. Today 44 of the 52 analog lessons rest on Baker alone. | No |
| 4 | Paul Jespers and Boris Murmann | *Systematic Design of Analog CMOS Circuits: Using Pre-Computed Lookup Tables* | 1st | 2017 | 978-1-107-19225-6 | It is the only textbook on the gm/ID method, and it closes the known gap in chapter 32. | No |
| 5 | J. Bhasker and Rakesh Chadha | *Static Timing Analysis for Nanometer Designs* | 1st | 2009 | 978-0-387-93819-6 | It is the standard text on Liberty timing models, constraints, corners and derating. Today those lessons rest on short inserts and OpenSTA documentation. | No |
| 6 | Marcel Pelgrom | *Analog-to-Digital Conversion* | 4th | 2022 | 978-3-030-90807-2 | It is the leading converter text. It covers sampling, comparators, SAR converters, mismatch and converter measurement for the capstone and bring-up. | No |
| 7 | Chenming Hu | *Modern Semiconductor Devices for Integrated Circuits* | 1st | 2010 | 978-0-13-608525-6 | It is a short device text written for IC designers, and it replaces a layout book's survey in chapters 3 and 4. | No (Sze and Lee, 3rd ed., is owned but less suitable) |

Rank 2 (Weste and Harris) and rank 3 (Kahng et al.) are already owned. The VLSI review first listed Kahng as a purchase. The Eagle file `978-3-030-96415-3.pdf` turned out to be its 2nd-edition ebook, so it is not a purchase, and `chip-design.md` was corrected to match.

### Algebra from Arithmetic to Tensors (arithmetic-to-tensors)

| Rank | Author | Title | Edition | Year | ISBN-13 | Why it is the best choice | Owned |
|---|---|---|---|---|---|---|---|
| 3 | Grey Ballard and Tamara G. Kolda | *Tensor Decompositions for Data Science* | 1st | 2025 | 978-1-009-47167-1 (probably hardback; unconfirmed) | It is the first full textbook on CP and Tucker decompositions and their computation, and it fills the book's end point, chapter 59. | No |
| 4 | John H. Hubbard and Barbara Burke Hubbard | *Vector Calculus, Linear Algebra, and Differential Forms* | 5th | 2015 | 978-0-9715766-8-1 | It builds multivariable calculus on linear algebra, with proofs, defining the derivative as a linear map. | No |
| 5 | Lloyd N. Trefethen and David Bau III | *Numerical Linear Algebra* | 25th anniversary | 2022 | 978-1-611977-15-8 (format unconfirmed) | It is the standard teaching text for LU, QR, conditioning and computing eigenvalues. Golub and Van Loan is a reference rather than a text to learn from. | No |
| 6 | Richard Rusczyk | *Introduction to Geometry* (AoPS) | 2nd | year unconfirmed | 978-1-934124-08-6 | It teaches volume and surface area at the right level and in the series' voice. | Eagle has the 1st ed. only |
| 6 | David Patrick | *Introduction to Counting & Probability* (AoPS) | 2nd | year unconfirmed | 978-1-934124-79-6 (unconfirmed) | It teaches counting and the binomial theorem at the right level. Today these lessons cite Chartrand. | Eagle has the 1st ed. only |
| 8 | Richard Rusczyk | *Introduction to Algebra* (AoPS) | 2nd | year unconfirmed | 978-1-934124-14-7 | This is the current edition of a spine book. | Eagle and atlas have the 2007 1st ed. |
| 8 | Richard Rusczyk | *Precalculus* (AoPS) | 2nd | year unconfirmed | 978-1-934124-26-0 | This is the current edition of a spine book. | Eagle and atlas have the 2009 1st printing, mislabelled "2E" |

Optional: David Freedman, Robert Pisani and Roger Purves, *Statistics*, 4th ed. (2007), 978-0-393-92972-0, for describing data; John R. Taylor, *An Introduction to Error Analysis*, 3rd ed. (2022), 978-1-940380-08-7, for uncertainty.

Rank 1 (Axler, 4th ed.) is a free open-access download, and rank 2 (Wright and Recht, Boyd and Vandenberghe, and Nocedal and Wright) is already owned.

### Probability from Sampling to Inference (probability-and-statistics)

| Rank | Author | Title | Edition | Year | ISBN-13 | Why it is the best choice | Owned |
|---|---|---|---|---|---|---|---|
| 1 | Geoffrey Grimmett and David Stirzaker | *Probability and Random Processes* | 4th | 2020 | 978-0-19-884760-1 or 978-0-19-884759-5 (one is paperback, one hardback; Open Library does not say which) | It is the one rigorous text that covers everything Yates and Goodman and Resnick did, from conditioning through convergence, Markov chains, Poisson processes, Brownian motion and stationary processes. | No |
| 2 | Alan Agresti | *Foundations of Linear and Generalized Linear Models* | 1st | 2015 | 978-1-118-73003-4 (hardcover) | It is a single rigorous source for least squares, ANOVA, GLMs, logistic and Poisson regression, and regularisation. Today 13 regression lessons rest on one source each. | No |
| 3 | Peng Ding | *A First Course in Causal Inference* | 1st | 2024 | 978-1-032-75862-6 (format unconfirmed) | It gives the design chapter its first design text and gives Hernán and Robins a formal partner for IPW, matching and instrumental variables. | No |
| 4 | Larry Wasserman | *All of Nonparametric Statistics* | 1st | 2006 | 978-0-387-25145-5 | It is the rigorous standard for density estimation and smoothing, which is all of chapter 51. | No (Eagle has *All of Statistics* only) |
| 5 | Ricardo Maronna, R. Douglas Martin, Víctor Yohai and Matías Salibián-Barrera | *Robust Statistics: Theory and Methods (with R)* | 2nd | 2019 | 978-1-119-21468-7 (hardcover) | It is the modern standard for trimmed means, M-estimators and the influence function. | No |

Optional: Christian Robert, *The Bayesian Choice*, 2nd ed. (2007), 978-0-387-71598-8, for the decision-theory chapter, which is adequate without it.

### Set Theory from Proofs to Incompleteness (set-theory)

| Rank | Author | Title | Edition | Year | ISBN-13 | Why it is the best choice | Owned |
|---|---|---|---|---|---|---|---|
| 1 | David Marker | *An Invitation to Mathematical Logic* (GTM 301) | 1st | 2024 | 978-3-031-55367-7 (hardcover) | It fixes the thinnest part of the book, with Tarski–Vaught, Löwenheim–Skolem and a full chapter on ultraproducts, and it replaces the 1967 Shoenfield scan. | No |
| 2 | Herbert B. Enderton | *Elements of Set Theory* | 1st | 1977 | 978-0-12-238440-0 | Its chapters cover Parts II to V in order, including the construction of ℤ, ℚ and ℝ, which Halmos lacks and the outline now takes from an appendix of Krantz. | No |
| 3 | Dexter C. Kozen | *Automata and Computability* | 1st | 1997 | 978-0-387-94907-9 (hardcover) | It is a rigorous, lesson-sized second voice to Sipser and replaces Erickson's unfinished notes. It is strongest on Myhill–Nerode and minimisation. | No |
| 4 | Daniel J. Velleman | *How to Prove It: A Structured Approach* | 3rd | 2019 | 978-1-108-43953-4 (paperback) | Its method is Part I's stated purpose. The change it serves touches chapters the user earlier asked to keep, so it needs the user's agreement. | No |
| 5 | Kenneth Kunen | *Set Theory* (Studies in Logic 34) | 2011 revision | 2011 | 978-1-84890-050-9 (paperback) | It is the standard text on relativisation, absoluteness and models of ZFC, and it proves what Jech asserts. | Eagle has the 1980 predecessor as an image-only scan, usable until this arrives |
| 6 | Steve Awodey | *Category Theory* (Oxford Logic Guides 52) | 2nd | 2010 | 978-0-19-923718-0 (paperback) | It is the best plain text for cartesian closed categories, Heyting algebras and monads, in a book whose second half is logic. | No |
| 7 | Dirk van Dalen | *Logic and Structure* | 5th | 2013 | 978-1-4471-4557-8 (format unconfirmed) | It is the standard natural-deduction text with a Henkin proof, and it matches chapters 77 and 78. | No |
| 8 | Michael Mitzenmacher and Eli Upfal | *Probability and Computing* | 2nd | 2017 | 978-1-107-15488-9 (hardback) | It develops probability for randomised computation and replaces Rosen in chapter 71. The algorithms review also lists it as optional. | No |

Conditional: for lessons 59.2 and 59.3, buy Boolos, Burgess and Jeffrey, *Computability and Logic*, 5th ed. (2007), 978-0-521-70146-4, or Enderton, *Computability Theory* (2010), 978-0-12-384958-8. Do this only if a look inside confirms that the book proves the equivalence of Turing machines for partial functions.

### Algorithms from Euclid to Satisfiability (algorithms)

| Rank | Author | Title | Edition | Year | ISBN-13 | Why it is the best choice | Owned |
|---|---|---|---|---|---|---|---|
| 1 | Donald E. Knuth | *The Art of Computer Programming*, Vol. 4A, *Combinatorial Algorithms, Part 1* | 1st | 2011 | 978-0-201-03804-0 | It is the published text for sections 7 to 7.2.1.7 (Parts XV and XVI). | Drafts only. The Eagle file `Knuth ArtComputerProgramVol4A 1E.pdf` is byte-identical to the 2004–2011 pre-fascicle draft in atlas, despite its name. |
| 1 | Donald E. Knuth | *The Art of Computer Programming*, Vol. 4B, *Combinatorial Algorithms, Part 2* | 1st | 2022 (© 2023) | 978-0-201-03806-4 | It is the published text for the book's end point, 7.2.2 to 7.2.2.2, including the multiplicities that the drafts lack. | Drafts only. The Eagle file `Knuth ArtComputerProgramVol4B 1E.pdf` is byte-identical to the 2015–2017 pre-fascicles in atlas. |
| Required | Ronald Graham, Donald Knuth and Oren Patashnik | *Concrete Mathematics* | 2nd | 1994 | 978-0-201-55802-9 | The outline already cites it in 42 lessons, 17 of them with no other source, and no copy is owned. | No |
| 2 | Robert J. Vanderbei | *Linear Programming: Foundations and Extensions* | 5th | 2020 | 978-3-030-39414-1 | It is current and rigorous, and it has a titled section for every linear-programming lesson. | No (Dantzig and Thapa are in Eagle as a fallback) |
| 2 | Ravindra Ahuja, Thomas Magnanti and James Orlin | *Network Flows: Theory, Algorithms, and Applications* | 1st | 1993 | 978-0-13-617549-0 | It is the definitive text on preflow-push and minimum-cost flow. | No |
| 3 | David P. Williamson and David B. Shmoys | *The Design of Approximation Algorithms* | 1st | 2011 | 978-0-521-19527-0 | It is the standard approximation text, with a proved theorem for every lesson in chapters 63 and 64. An authorised free PDF also exists. | No |
| 3 | Fedor V. Fomin and Dieter Kratsch | *Exact Exponential Algorithms* | 1st | 2010 | 978-3-642-16532-0 | It is the standard text on branching for 3-SAT and independent set and on dynamic programming over subsets. | No |
| 3 | Christos Papadimitriou and Kenneth Steiglitz | *Combinatorial Optimization: Algorithms and Complexity* | Dover reprint | 1998 | 978-0-486-40258-1 | It gives branch and bound a formal treatment in place of Skiena's C code, and it is inexpensive. | No |
| 4 | Rajeev Motwani and Prabhakar Raghavan | *Randomized Algorithms* | 1st | 1995 | 978-0-521-47465-8 | It is the standard monograph on treaps, skip lists, perfect hashing, minimum cut and tail bounds. | No |
| 5 | Dan Gusfield | *Algorithms on Strings, Trees, and Sequences* | 1st | 1997 | 978-0-521-58519-4 | It is the standard strings text, with full Boyer–Moore and its linear-time proof. | No |
| 6 | Graham Cormode and Ke Yi | *Small Summaries for Big Data* | 1st | 2020 | 978-1-108-47744-7 | It is the standard book on sketches: Bloom filters, count-min and distinct counting. | No |

Optional: de Berg, Cheong, van Kreveld and Overmars, *Computational Geometry*, 3rd ed. (2008), 978-3-540-77973-5; Sanders, Mehlhorn, Dietzfelbinger and Dementiev, *Sequential and Parallel Algorithms and Data Structures* (2019), 978-3-030-25208-3. Mitzenmacher and Upfal is also optional here, but it is already bought for set theory.

The boxed set of Volumes 1 to 4B (978-0-13-793510-9, copyright 2023) replaces the two single volumes only if printed copies of Volumes 1 to 3 are also wanted.

### Interpretability from Circuits to Safety (interpretability-and-alignment)

| Rank | Author | Title | Edition | Year | ISBN-13 | Why it is the best choice | Owned |
|---|---|---|---|---|---|---|---|
| 1 | Nathan Lambert | *Reinforcement Learning from Human Feedback* | 1st print edition | 2026 | 978-1-63343-430-1 (binding unconfirmed) | It is the only book on language-model post-training, and it should anchor Part X (chapters 33 to 37). Today the outline cites it in one chapter, through its free web version. | No |
| 3 | Judea Pearl | *Causality: Models, Reasoning, and Inference* | 2nd | 2009 | 978-0-521-89560-6 (hardback) | It is the definitive text on structural causal models, interventions and direct and indirect effects, which activation patching and causal abstraction rest on. | No |
| 4 | Sumio Watanabe | *Mathematical Theory of Bayesian Statistics* | 1st | 2018 | 978-1-4822-3806-8 (hardback; from retailer and library records only) | It is the teachable account of singular learning theory, by its founder, for chapter 31. | No |
| Cited already | Sumio Watanabe | *Algebraic Geometry and Statistical Learning Theory* | 1st | 2009 | 978-0-521-86467-1 (hardback) | It is the canonical monograph that chapter 31 already cites for its formal statements. | No |
| Cited already | Bernard J. Baars | *A Cognitive Theory of Consciousness* | 1st | 1988 | 978-0-521-42743-5 (paperback); 978-0-521-30133-6 (hardback) | It is the origin of global workspace theory, which lesson 28.1 already cites. | No |

Rank 2 (Bishop and Bishop) and the reinforcement-learning basics (Sutton and Barto) are already owned.

### Already owned

These recommended books are already in the library and need copying into `sources/`, not buying: Dally and Harting, *Digital Design: A Systems Approach*; Weste and Harris, *CMOS VLSI Design*, 4th ed.; Kahng, Lienig, Markov and Hu, *VLSI Physical Design*, 2nd ed.; Wright and Recht, *Optimization for Data Analysis*; Boyd and Vandenberghe, *Convex Optimization*; Nocedal and Wright, *Numerical Optimization*, 2nd ed.; Crawford, *Introduction to Number Theory* (AoPS), 2nd ed.; Russell and Norvig, *Artificial Intelligence: A Modern Approach*, 4th ed.; Cormen et al., *Introduction to Algorithms*, 3rd ed.; Bishop and Bishop, *Deep Learning: Foundations and Concepts*; Sutton and Barto, *Reinforcement Learning*, 2nd ed.; and Kunen's 1980 *Set Theory* as a stopgap.

### Free documents

- Axler, *Linear Algebra Done Right*, 4th ed. (Springer, 2024; print ISBN 978-3-031-41025-3). It is open access, and the print copy is optional.
- IEEE 1800-2023 (SystemVerilog) and IEEE 1800.2-2020 (UVM). Both are free through the IEEE GET Program, which needs a free IEEE account that the user would create.
- RISC-V Instruction Set Manual, Volume II (Privileged Architecture), and the RISC-V PLIC Specification v1.0.0.
- Clifford Cummings's SNUG papers on coding style, resets, FSMs, asynchronous FIFOs and clock domain crossing.
