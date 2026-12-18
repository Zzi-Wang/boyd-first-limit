# The first limit point of Mahler measures of nonreciprocal irreducibles

[Manuscript (PDF)](manuscript/Boyd_First_Limit.pdf) · [LaTeX source](manuscript/en/Boyd_First_Limit.tex) · [Lean source](first_limit_lean/)

Let $M$ denote the multiplicative Mahler measure. For $P\in\mathbb{Z}[z]$ of degree $d$ with $P(0)\ne 0$, write $P^{\mathrm{rev}}(z)=z^dP(z^{-1})$. Let $\mathcal S$ be the set of $M(P)$ for polynomials $P$ irreducible in $\mathbb{Z}[z]$ with $P(0)\ne 0$, $P^{\mathrm{rev}}\ne P$, and $P^{\mathrm{rev}}\ne -P$. The manuscript proves the irreducible form of Boyd's first-limit-point conjecture.

$$
\min \mathcal S' = M(1+x+y)=1.38135644\ldots ,
$$

where $\mathcal S'$ denotes the derived set of $\mathcal S$ in $\mathbb R$.

The proof combines the sparse quotient representation of Draft 23, the relation lattice and monomial specialization arguments of Draft 26, and the multivariate lower bound and trinomial sequence of Draft 27. The specialization step invokes the theorem of Bombieri, Masser, and Zannier on bounded relations at common non-torsion zeros. [Amoroso, Sombra, and Zannier, Theorem 2.2](https://doi.org/10.1007/s00209-017-1860-9)

The manuscript is pending independent peer review.

## Scope of the Lean formalization

| Proof component | Lean source |
| --- | --- |
| Draft 23. Entropy argument and quotient representation with bounded total coefficient length | [Manuscript.D23.sparse](first_limit_lean/D23Sparse.lean#L11) |
| Draft 26. Fixed coefficient lists, relation lattices, and reduced pairs of Laurent polynomials | [D26SparseWords.lean](first_limit_lean/D26SparseWords.lean), [RelationLattice.lean](first_limit_lean/RelationLattice.lean), and [D26LimitPair.lean](first_limit_lean/D26LimitPair.lean) |
| Draft 26. Convergence of Mahler measures under monomial specialization and the low-rank cases | [D26BoydLawton.lean](first_limit_lean/D26BoydLawton.lean) and [D26SmallRank.lean](first_limit_lean/D26SmallRank.lean) |
| Draft 27. Choice of a direction, estimates for the first two relevant coefficient layers, and the multivariate lower bound | [D27Geo.lean](first_limit_lean/D27Geo.lean) and [FirstLimit.multivariate_lower_bound](first_limit_lean/D27Sharp.lean#L752) |
| Draft 27. An irreducible trinomial sequence exhibiting $M(1+x+y)$ as an accumulation point | [FirstLimit.rho_mem_derivedSet](first_limit_lean/D27Attainment.lean#L1790) |
| Univariate lower bound conditional on the finite-relation hypothesis | [FirstLimit.torsion_specialization_of_finite_relations](first_limit_lean/D27LimitReduction.lean#L42) and [FirstLimit.lower_bound_of_torsion_specialization](first_limit_lean/D27LimitReduction.lean#L119) |

The finite-relation assertion in arbitrary dimension, [FirstLimit.FiniteRelationBound](first_limit_lean/D27LimitReduction.lean#L32), remains to be proved in Lean. The existing development includes the bivariate resultant case, a comparison between height and degree for isolated intersections, and a reduction to two-dimensional sections or translates for sufficiently large exponents. The unconditional least-element statement is formulated as [FirstLimit.FirstLimitStatement](first_limit_lean/FirstLimit.lean#L40).

The formal proof that $M(1+x+y)$ is an accumulation point uses the subsequence $1+z+z^{6k}$, for which each trinomial is coprime to its reversal. The Lean coefficient estimates use explicit rational bounds. The manuscript cites the asymptotic formula of Boyd and Duke for the convergence of the trinomial measures.

## Reproducing the verification

Run the following commands from the repository root with Python 3 and Elan. The repository pins Lean 4.37.0 and its Mathlib dependency.

```sh
lake exe cache get
lake env python first_limit_lean/verify.py --partial
python scripts/verify_first_limit.py
```

The partial verification recompiles the Lean modules in a temporary directory, replays each module in the Lean kernel, and checks transitive axiom dependencies. The SHA-256 hashes in [sources.json](first_limit_lean/sources.json) identify the versions of the original drafts used for the verification.

The recorded run recompiled and replayed 78 modules. The transitive axiom dependencies of 2,375 declarations were checked against the standard Lean axioms `propext`, `Classical.choice`, and `Quot.sound`. The [verification log](first_limit_lean/verification.txt) records the source hashes and kernel replay results.

## Compiling the manuscript

Use TeX Live with the Annals of Mathematics document class `aomart`. Run the following command from `manuscript/en`.

```sh
latexmk -pdf Boyd_First_Limit.tex
```
