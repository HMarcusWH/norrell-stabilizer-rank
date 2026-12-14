# Norrell block search and exact capability reuse

## Results

This track found a reusable exact local rewrite and five smaller explicit product-stabilizer decompositions. It also inherited cheaper phase-twisted primitives from previously certified decompositions, reused the improved witnesses a second time, and recomputed an exact tensor-composition envelope.

| Copies | Previous bound | Explicit new bound | Fixed-outside fibers replaced |
|---:|---:|---:|---:|
| 11 | 139 | 138 | 1 |
| 12 | 231 | 230 | 1 |
| 13 | 323 | 322 | 1 |
| 16 | 1,211 | 1,198 | 13 |
| 19 | 4,790 | 4,684 | 106 |

The five `N-m*-fiber-upper-*.json` files contain every coefficient and atom word. The independent audit checked every exported file against its earlier exact witness by cancellation on the changed fibers. It also checked all physical amplitudes at sizes 11, 12, 13 and rejected five corrupted-coefficient controls. See `../audit/fiber_witnesses/receipt.json`. These are constructive upper bounds; no optimality claim for the physical stabilizer rank is made.

The final composition closure improves 659 of the 1,000 recorded positive copy counts against the previous campaign. The second inheritance pass strengthens 456 of the bounds already obtained by first-generation inheritance plus the local rewrite. Representative direct compact constructions are:

| Copies | Previous tensor bound | Final bound |
|---:|---:|---:|
| 25 | 73,656 | 72,406 |
| 26 | 103,716 | 102,744 |
| 28 | 265,052 | 264,080 |
| 29 | 379,872 | 378,414 |
| 31 | 930,563 | 926,710 |
| 32 | 1,466,521 | 1,435,096 |
| 34 | 3,408,296 | 3,396,286 |
| 35 | 5,664,250 | 5,611,324 |
| 37 | 12,778,472 | 12,639,838 |
| 38 | 21,589,392 | 21,587,934 |
| 41 | 80,201,278 | 80,200,306 |
| 44 | 293,746,576 | 293,745,118 |

These larger results have compact algebraic certificates, not fully expanded lists of millions of atom words. Their complete construction recipes and primitive dependencies are in `compact_construction_certificates.json`; all counts and tensor choices through 1,000 are in `tensor_envelope_final.csv`.

The best exponent in this construction dictionary remains

\[
\gamma=\frac{\log_3(10552)}{21}=0.40154859734687665\ldots .
\]

The uniform remainder bound remains 7,671. Exact rational residue potentials certify eventual period 21 and multiplicative growth 10,552 for this finite tensor-generating set, with sufficient threshold 122. This is optimality of the recorded tensor-composition problem, not a lower bound on stabilizer rank.

## The exact local improvement

Write \(A=(1,1,-2)\), \(B=(-1,-1,-1)\), \(P_k=A+\omega^kB\), and \(\omega^2+\omega+1=0\). A macro block supplies

\[
Z_i(k)=X_i+\omega^kY_i
=A^{\otimes n_i}+\omega^k y_i B^{\otimes n_i}
\]

using a fixed number of physical product atoms. Put

\[
c_u=-\sum_{\substack{3\leq j\leq u\\3\mid j}}
\binom uj(-1)^{u-j}.
\]

After fixing an outside atom word containing \(u\) pure-\(Y\) blocks, two inside blocks contribute

\[
F_u=c_uZ_0Z_0+c_{u+1}(Z_0Y+YZ_0)+c_{u+2}YY.
\]

Here the same phase label on different macro blocks need not denote the same physical size. Exact Encabulator linear algebra found

\[
F_u=\alpha_u Z_0Z_0+\beta_u Z_1Z_1+\eta_u YY,
\]

where

\[
\alpha_u=c_u+\frac{2+\omega}{3}c_{u+1},\qquad
\beta_u=-\frac{2+\omega}{3}c_{u+1},\qquad
\eta_u=(1-\omega)c_{u+1}+c_{u+2}.
\]

The identity holds in all four formal \(X/Y\) coordinates. `fiber_refinement.py` verifies its three coefficient-basis cases using the actual pinned Encabulator. If one block is a singleton of cost 1 and the other costs \(d\), the original four macro products cost \(2d+2\), while the new three cost \(2d+1\). This saves one physical term per eligible outside fiber. The nonzero-coefficient range needed by the bounded constructions is checked explicitly.

For example, the 12-copy witness uses three triples, a pair, and a singleton. The all-\(B\) outside triple word leaves a six-term pair-plus-singleton fiber. The new identity replaces it by five terms, giving 230.

The general phase-averaging construction is certified by

\[
\mathbf1_{3\mid u}+\sum_{j=3}^u\binom uj c_j=\mathbf1_{u=0}.
\]

Each used compact certificate checks this formal Boolean identity at every required degree. Substituting separately verified macro identities then gives the full physical equality. Duplicate physical words can only reduce the reported term-count upper bound.

## First and second inheritance

A full exact witness for \(A^{\otimes n}\) containing nonzero pure-\(B\) coefficient \(b\) immediately gives a primitive for

\[
A^{\otimes n}-bB^{\otimes n}
\]

with one fewer term. For \(n\) coprime to 3, choose \(r\) with \(rn\equiv k\pmod3\) and apply the invertible local linear map \(A\mapsto A\), \(B\mapsto\omega^rB\). A physical atom word rotates each \(P_j\) label to \(P_{j+r}\), and its coefficient acquires \(\omega^{r\#B}\). Merely rotating the labels would be incorrect.

The first acquisition includes size 4 at cost 6 with scalar −1, size 7 at cost 25 with scalar 4, and size 8 at cost 35 with scalar −4. All phases through size 7 were additionally solved with Encabulator; the independent audit checked the physical amplitudes and emitted kernel-checked Lean amplitude certificates for sizes 4, 7, 8. The frozen catalogue is `inherited_block_results.json`.

The final inheritance pass uses the independently audited improved full witnesses:

| Size | Full witness cost | Removed pure-B coefficient | New primitive cost | New scalar \(y=-b\) |
|---:|---:|---|---:|---|
| 11 | 138 | \(-6-4\omega\) | 137 | \(6+4\omega\) |
| 13 | 322 | \(-6-4\omega\) | 321 | \(6+4\omega\) |
| 16 | 1,198 | \(9+10\omega\) | 1,197 | \(-9-10\omega\) |
| 19 | 4,684 | \(-9-19\omega\) | 4,683 | \(9+19\omega\) |

All removed coefficients are nonzero. `second_generation.py` checks the local linear substitution on physical \(A,B,P_0,P_1,P_2\), all phase congruences, all word-coefficient phase factors, and all phase support sizes. Source hashes and canonical phase hashes are in `second_generation_catalogue.json`. Size 12 is deliberately excluded from this uniform global-rotation rule because 12 is divisible by 3.

## Fixed-domain comparisons and removal ablations

Every catalogue comparison uses exactly 12,622 identical proposal tuples: zero to 32 triples, zero to 4 pairs, zero to 6 singletons, and at most one extra block of size 4,5,7,8,10,11,13,16,17,19,20,23, with total size at most 100. Every closure shares the previous campaign's finite generating set and runs through 1,000 copies. An old-catalogue entry lacking a previous specialized primitive has the valid fallback consisting of its previous full witness plus one pure-\(B\) term.

| Variant | Improved copy counts among 1–1,000 versus previous campaign |
|---|---:|
| Old catalogue, no direct fiber rewrite | 0 |
| First inherited catalogue, no direct fiber rewrite | 647 |
| Old catalogue plus direct fiber rewrite | 516 |
| First inherited catalogue plus direct fiber rewrite | 659 |
| Second inherited catalogue, no direct fiber rewrite | 654 |
| Second inherited catalogue plus direct fiber rewrite | 659 |

The second-generation variant without a direct fiber rewrite **still inherits primitives derived from the fiber improvement**. It ablates direct application only; it does not remove all fiber ancestry. These deterministic construction-template comparisons do not establish a statistical RACR benefit.

First-generation removal ablations revert each useful acquired cost to the old valid fallback. They show, among other effects, a role for size 4 at copy 25, size 8 in two eventual residue classes, and size 23 in two other eventual residue classes. The exact changed-size lists are in `composition_results.json`.

The final second-generation ablations revert one acquired cost to its first-generation value while keeping the other inputs fixed:

| Reverted size | Restored cost | New cost | Final tensor entries worsened among 1–1,000 |
|---:|---:|---:|---:|
| 11 | 138 | 137 | 0 |
| 13 | 322 | 321 | 141 |
| 16 | 1,210 | 1,197 | 314 |
| 19 | 4,789 | 4,683 | 1, at copy 35 |

This is concrete reuse with bounded negative controls: the size 11 capability is valid but does not improve the final envelope in this domain.

## Negative searches and limits

The prior campaign's obstruction concerned at most three physical coordinates of its original witnesses. This track did not treat that result as a general obstruction. It tested different macro fibers of newer mixed witnesses.

- Two triple blocks: all 1,105 supports of lower physical cost in the 16-column macro dictionary were rejected for the four tested correction types. This involves six physical coordinates, but it does not exhaust all \(4^6\) physical atom words.
- Unequal macro pairs: pair-plus-singleton and triple-plus-singleton gave the new rewrite. Triple-plus-pair and pair-plus-pair did not improve in the tested outside-\(B\) range 2–5. This covers the relevant nontrivial triple-plus-pair correction fibers of the supplied 17- and 20-copy mixed witnesses.
- The 23-copy witness's two internal singleton coordinates have one term per fixed-outside fiber; an internal triple plus one singleton has at most three. The new singleton rewrite therefore has no direct insertion at those locations. This is not a general impossibility result for the 23-copy witness.
- The supplied 33-copy compact rank-two witness was tested at all six symmetry-representative pairs of triple blocks and every nonempty outside-\(B\) mask. There are 75 normalized four-coordinate targets. All 22,179 cheaper macro supports were rejected, using 3,830,150 Encabulator rational operations. The bound 2,383,468 remains unchanged. Empty outside masks and the full physical dictionary were excluded.

Each rejected exact support is checked against an independently replayed left-annihilator witness inside `exact.solve`. The stored records state the precise restricted domain; they are not lower bounds on global rank.

## Software, replay, and scope of Encabulator use

The search adapters are ordinary Python programs with no LLM calls. They call the actual `ObservationFactor` and `Work` implementation in the pinned Encabulator for exact support feasibility. The integer composition closure is a task-specific adapter. The AI chose and revised the research routes; those decisions are not inside Encabulator.

Pinned Encabulator commit:

`f8169b150b069919f16097961994059162c61d1e`

Pinned `companions/discovery/discover.py` SHA-256:

`163c05ac8d31b93261c0d9a2c884bd989cb9e1061d59d590e65302efd8429399`

Use Python 3.10 or later and the pinned checkout. Set `ENCABULATOR_ROOT` to that checkout and `NORRELL_BASELINE` to the extracted previous campaign containing `inputs/` and `norrell_work/`. The code also recognizes nearby bundled checkout and baseline folders. Run the scripts from a writable copy if preserving the supplied result hashes is important:

```bash
python inherited_blocks.py
python macro_fibers.py
python unequal_macros.py
python fiber_refinement.py
python compositions.py
python rank2_macro_lift.py
python second_generation.py
```

Scripts regenerate their result files; timing fields naturally vary. The two catalogue generations and two composition outputs use distinct filenames. No repository mutation or publication is performed.

The exact research route was: inherit valid primitives; test a larger certified macro projection; find an unequal-pair improvement; generalize and audit its identity; apply it to whole witnesses; compare a fixed composition domain; test the requested existing 33-copy witness; inherit the newly audited capability; stop. This trace illustrates proposal, refinement, audit, and reuse. The separate controller experiment determines whether the operational RACR policy improves search efficiency; these mathematical gains alone do not answer that question.
