# Concept Notation

Every canonical concept page uses this notation. A page may add notation when its subject requires it, but it may not give an established symbol a different meaning. Formal definitions use only concepts declared in `depends_on`, with a link for each concept. Illustrative links belong in `related` and never serve as prerequisites.

## Natural Numbers

The set of natural numbers is $\mathbb{N} = \{0, 1, 2, \ldots\}$, so zero is a natural number. The successor of $n \in \mathbb{N}$ is $S(n)$.

## Sets and Ordered Pairs

Sets are capital italic letters, such as $A$, $B$ and $S$. Set-builder notation has the form $\{x \in A : P(x)\}$. The empty set is $\varnothing$, and $A \subseteq B$ says that $A$ is a subset of $B$, with equality allowed.

An ordered pair is $(a, b)$. The Cartesian product of $A$ and $B$ is $A \times B$.

## Functions and Binary Operations

A function from $A$ to $B$ is $f : A \to B$, and its value at $a \in A$ is $f(a)$. A binary operation on $S$ is $\ast : S \times S \to S$, with its value written $a \ast b$.

## Equivalence Relations

An equivalence relation on $A$ is $\sim$. The equivalence class of $a \in A$ is $[a]$, and the quotient set is $A/{\sim}$. A relation on $A$ is a subset of $A \times A$.

## Integers and Rationals

The integers are $\mathbb{Z}$. They are constructed as equivalence classes of pairs of natural numbers and written $a - b$ after the construction. The rationals are $\mathbb{Q}$. They are constructed as equivalence classes of pairs of integers and written $p/q$, with $q \ne 0$, after the construction.

## Fields

A field is $(F, +, \cdot)$, with additive identity $0$, multiplicative identity $1$, additive inverse $-a$ and multiplicative inverse $a^{-1}$ for $a \ne 0$. The two-element field is $\mathbb{F}_2$.

## Vector Spaces and Vectors

A vector space is $V$ over $F$. Vectors are bold, such as $\mathbf{u}$ and $\mathbf{v}$, and the zero vector is $\mathbf{0}$. Scalars are italic, such as $a \in F$. Scalar multiplication is juxtaposition, $a\mathbf{v}$. The space of lists of length $n$ with entries in $F$ is $F^n$; in particular, $\mathbb{F}_2^n$ is the space of binary lists of length $n$.

## Linear Combinations, Span and Bases

A linear combination of $\mathbf{v}_1, \ldots, \mathbf{v}_k$ is $a_1\mathbf{v}_1 + \cdots + a_k\mathbf{v}_k$, also written $\sum_{i=1}^{k} a_i\mathbf{v}_i$, with scalars $a_i \in F$. Every linear combination has finitely many terms. The span of a set $S$ of vectors is $\operatorname{span}(S)$, and $\operatorname{span}(\varnothing) = \{\mathbf{0}\}$. A basis is written as an ordered list $\mathcal{B} = (\mathbf{b}_1, \ldots, \mathbf{b}_n)$. The dimension of $V$ is $\dim V$. The coordinate vector of $\mathbf{v}$ relative to $\mathcal{B}$ is $[\mathbf{v}]_{\mathcal{B}} \in F^n$, and its entries are the components of $\mathbf{v}$ relative to $\mathcal{B}$. The standard basis of $F^n$ is $(\mathbf{e}_1, \ldots, \mathbf{e}_n)$, where $\mathbf{e}_i$ has $1$ in entry $i$ and $0$ elsewhere.

