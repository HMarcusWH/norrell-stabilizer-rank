# Exact mixed-block and ternary-code searches for Norrell product decompositions

## Results and scope

This directory records a bounded extension of the construction in the supplied
`norrell-product-stabilizer-rank-v1` archive. It contains explicit exact product
witnesses, independently replayable search code, and compact certificates for
larger ternary-code constructions. The strongest useful finite improvements
found here are:

| Copies | Product terms | Construction | Reference tensor envelope |
|---:|---:|---|---:|
| 4 | 7 | Pair, single, single | 7 |
| 7 | **26** | Triple, pair, two singles | 28 |
| 12 | **231** | Three triples, pair, single | 252 |
| 17 | **2,046** | Five triples, pair | 2,224 |
| 20 | **7,671** | Six triples, pair | 8,350 |
| 23 | **27,838** | Six triples, quintuple | 28,810 |
| 33 | **2,383,468** | Rank-two ternary phase code on eleven triples | 2,405,635 |

The reference envelope uses the paper's `R(t,s)` constructions, the two-term
one-copy decomposition, the seven-term four-copy bound, and tensor products of
these blocks. The four-copy bound is explicitly regenerated here. This is a
comparison against that specified collection of constructions, not a claim
about the best published unrestricted stabilizer rank. Without the four-copy
block, the corresponding twelve-copy reference value is 256. The parent
study's `../composition/baseline/` and `../composition/extended/` give the
composition calculations and the improved uniform remainder factor.

No searched construction count improves the paper's asymptotic exponent

\[
\gamma=\frac{\log_3 10552}{21}=0.40154859734687665\ldots.
\]

The statement is an exact comparison of every recorded minimum at each copy
count: `rank_bound**21 >= 10552**copies`. It does not assert global optimality
over arbitrary product states, arbitrary ternary codes, arbitrary block
identities, or possible further cancellations in the generic counting bound.
Historical priority of the identities or finite bounds is not established by
this computational study.

## Atoms and normalization

Let

\[
\omega^2+\omega+1=0,\qquad
A=(1,1,-2),\qquad B=(-1,-1,-1),\qquad P(k)=A+\omega^kB.
\]

The normalized Norrell vector is proportional to `A`; a nonzero global scalar
does not change the number of terms in a decomposition. All output atoms are
one-qutrit stabilizer vectors up to nonzero scalar:

\[
P(0)=-3|2\rangle,\quad
P(1)=(1-\omega)(1,1,\omega^2),\quad
P(2)=(1-\omega^2)(1,1,\omega),\quad
B=-(1,1,1).
\]

With `X|j> = |j+1 mod 3>` and `Z|j> = omega^j|j>`, the last three
phase vectors are eigenvectors of `XZ^2`, `XZ`, and `X`, respectively;
`|2>` is a `Z` eigenvector. Thus their tensor products are product stabilizer
states. The reported counts are constructive upper bounds, not lower bounds
or assertions that each witness is a shortest decomposition.

## The additional pair block

The useful extension is the exact identity

\[
3(A^{\otimes2}-B^{\otimes2})
=(1-\omega)P(1)^{\otimes2}+(2+\omega)P(2)^{\otimes2}.
\]

It supplies a two-term decomposition of a *twisted pair*, not a two-term
decomposition of `A^tensor2` itself. For any `k in {0,1,2}`, shifting both
`P` indices by `2k mod 3` gives

\[
Z_2(k)=A^{\otimes2}-\omega^k B^{\otimes2}
=\frac{(1-\omega)P(1+2k)^{\otimes2}
 +(2+\omega)P(2+2k)^{\otimes2}}3.
\]

The familiar triple block is

\[
Z_3(k)=A^{\otimes3}+\omega^kB^{\otimes3}
=\frac13\sum_{u=0}^2P(u)\otimes P(u)\otimes P(u+k).
\]

All phase indices in this document are modulo three.

## Mixed-block identity and counting formula

Suppose block `i` has size `l_i` and a decomposition with at most `p_i` terms
for all three phases:

\[
Z_i(k)=X_i+\omega^kY_i,\qquad
X_i=A^{\otimes l_i},\qquad Y_i=y_i B^{\otimes l_i}.
\]

The nonzero scalar `y_i` may differ between blocks. Ternary phase averaging
keeps precisely subsets whose cardinality is divisible by three. Boolean
Möbius inversion removes every surviving nonempty subset. Explicitly,

\[
\bigotimes_i X_i
=\frac13\sum_{k=0}^2\bigotimes_i Z_i(k)
+\sum_{T:\,|T|\ge3}c(|T|)
  \bigotimes_{i\notin T}Z_i(0)\bigotimes_{i\in T}Y_i,
\]

where

\[
c(u)=-\sum_{\substack{3\le j\le u\\3\mid j}}
\binom uj(-1)^{u-j}.
\]

For a fixed target monomial containing `u` of the `Y` variables, its total
coefficient is

\[
\mathbf1_{3\mid u}+\sum_{r=3}^{u}\binom urc(r)=\mathbf1_{u=0}.
\]

This gives a direct polynomial identity for arbitrary blocks; it does not
depend on numerical amplitude sampling. Define

\[
Q(z)=\prod_i(p_i+z)=\sum_jq_jz^j.
\]

The construction uses at most

\[
R=3q_0+\sum_{j\ge3}q_j=Q(1)+2q_0-q_1-q_2
\]

product terms. If there are `t` triples, `p` pairs, and `s` singles, this is

\[
R(t,p,s)=3\,3^t2^p+
\sum_{j\ge3}[z^j](3+z)^t(2+z)^p(1+z)^s.
\]

In particular, for `t >= 2` triples and one pair,

\[
R(t,1,0)=3\,4^t+(27-8t-t^2)3^{t-2}.
\]

The values `t=5` and `t=6` give 2,046 and 7,671. For the seven-copy case,
costs `(3,2,1,1)` give 18 outer terms, seven terms from three-block
corrections, and one all-`B` term: **26** in total. The explicit witness
generation coalesces identical product words and removes zero coefficients;
all displayed witness counts equal their final distinct, nonzero term counts.

## Verified local block library

The mixed search uses the following uniform three-phase identities:

| Size | Terms | Scalar `y` in `A^size + omega^k y B^size` | Common denominator |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 1 |
| 2 | 2 | -1 | 3 |
| 3 | 3 | 1 | 3 |
| 4 | 7 | -4 | 3 |
| 5 | 9 | 1 | 9 |
| 7 | 27 | 1 | 27 |

The four-copy twisted identity is

\[
3(A^{\otimes4}-4\omega^k B^{\otimes4})
=\sum_{u=0}^2 P(u+k)^{\otimes4}
-3\sum_{i=1}^{4}P(k)_i\otimes B_{\text{other three positions}}.
\]

The five- and seven-copy identities follow by applying a ternary average to
three child blocks of sizes `(3,1,1)` and `(3,3,1)`, respectively, and placing
the target phase `k` in the last child. `nested_witness.twisted` gives the
exact atom lists and scalars. Every one of these six identities was checked
for all three phases at every physical basis coordinate: 18 identities and
7,650 exact amplitudes in total. No library entry is merely a guessed rank.

## Rank-two phase codes

Let `H=[h_1,...,h_n]` be a rank-two matrix over `F_3`. Averaging over a phase
vector `z in F_3^2` projects onto zero-syndrome Boolean subsets:

\[
F_H=\frac19\sum_z\bigotimes_i(X_i+\omega^{z\cdot h_i}Y_i)
=\sum_{S:H\mathbf1_S=0}X_{\bar S}Y_S.
\]

For nonempty `T`, set

\[
c_H(T)=-\sum_{\substack{\varnothing\ne S\subseteq T\\H\mathbf1_S=0}}
(-1)^{|T|-|S|},\qquad c_H(\varnothing)=0.
\]

Then the correction `sum_T c_H(T) Z_barT(0) Y_T` converts `F_H` to
`tensor_i X_i`. The count is

\[
9\prod_i p_i+
\sum_{T:c_H(T)\ne0}\prod_{i\notin T}p_i.
\]

The useful 33-copy certificate has four columns `(0,1)`, four `(1,1)`, and
three `(1,2)`, with a triple block at each column. Its 1,594,323 outer
terms and 789,145 correction terms sum to **2,383,468**. The compact JSON
lists all nonzero Möbius coefficients and the exact reconstruction rules.
`rank2_certificate.py` independently checks all 2,048 formal monomials with
unbounded Python integers, by both subset Möbius inversion and Eisenstein
Fourier arithmetic. Each correction term's `B` support identifies its
subset; each local triple word identifies its internal and external phases;
rank two makes the outer phase vector unique. These observations certify
that the stated product terms are distinct and nonzero without writing out
millions of words.

Two additional exact compact checks record a 20-copy rank-two construction
with 8,203 terms and a 36-copy construction with 8,884,333 terms. The former
is superseded by the mixed-pair witness; the latter is worse than tensoring
two available eighteen-copy blocks. They remain useful independent checks
of the search arithmetic.

## Exact bounded search domains

These are parameter configurations, including symmetry-equivalent cases.
The counts should not be read as counts of inequivalent mathematical problems.

| Search | Exact domain | Configurations |
|---|---|---:|
| Pure rank-two | Columns from `(1,0),(0,1),(a,a),(b,2b mod 3)` for all four choices `a,b in {1,2}`; 0–10 triples per direction; 1–27 total triples; at least two active directions | 51,200 |
| Mixed rank-two | Same four orientation patterns; 0–15 triples per direction; 1–28 total triples; 0–4 total singles distributed among the four directions; at most 31 total blocks; at least two active directions | 7,654,420 |
| Rank-two with pairs | Same four orientation patterns; 0–10 triples per direction; 1–24 total triples; 0–2 total pairs and 0–2 total singles distributed among the directions; at least two active directions | 9,938,160 |
| Mixed local blocks | Counts 0–6 for size 1, 0–23 for size 3, 0–11 for size 5, 0–3 for size 4, 0–5 for size 7, 0–4 for size 2; retain total copies 1–100 | 144,945 |

The rank-two domain allows only one orientation in each projective direction.
It excludes matrices containing both `h` and `-h` in the same direction,
zero columns, additional block types, and phase rank above two. No completeness
claim about all rank-two ternary matrices is made. The pure rank-two domain is
contained in the mixed domain.

The rank-two searches compute exact support indicators `c_H(T) != 0` in
`Z[omega]`, then use binomial transforms to count expansions. NumPy signed
64-bit integers are safe on every admitted output: the selected total block
count is at most 31, the transforms are lower triangular, and higher-index
overflow cannot contribute to a lower-index result. The admitted magnitude
is below `4**31 + 3**33 < 2**63`; the single-block finite differences only
depend on entries whose total index is within the admitted bound. The
selected rank-two certificates are additionally recomputed with unbounded
Python integers. The nested search uses Python integers throughout.

Floating logarithms select convenient display order. They are not used to
certify the negative exponent result. The exact cross-power comparisons
cover all 84 per-copy minima in the mixed rank-two result and all 100
per-copy minima in the nested result, and all 75 per-copy minima in the
rank-two search with pairs. They therefore cover every recorded candidate
count. The best searched exponent remains the seven-triple
construction, at 21 copies and 10,552 terms.

The final rank-two search with pairs does not improve the parent study's
extended tensor envelope at any admitted copy count. It reproduces the
33-copy bound and improves some uncomposed rank-two counts that are already
superseded by tensor products of the available blocks.

## Verification layers and the Encabulator's role

`nested_witness.py` is a new task-specific construction adapter. It performs
ordinary exact arithmetic, combinatorial enumeration, and deterministic
code generation; it contains no model calls. The search grammar and the pair
identity were supplied during this investigation. These scripts should not
be described as an autonomous discovery by the pre-existing Encabulator.

Verification is separated into independently implemented layers:

1. `nested_witness.py` checks all 18 local identities with the supplied
   archive's standalone verifier, verifies the formal mixed-block identity,
   and generates every final sparse term list. It directly exhausts all
   81 and 2,187 physical amplitudes for the four- and seven-copy witnesses.
   Its larger-witness coordinate probes are regression checks, not the
   mathematical justification of those witnesses.
2. `../sparse_search/verify_mixed_witnesses.py` imports neither this generator
   nor the supplied verifier. It uses the pinned Encabulator's exact
   arithmetic/observation machinery, certifies the local identities, checks
   every formal macro-block coefficient, reconstructs the rational sparse
   witness, and checks exact term-map equality. It also recovers all 26
   seven-copy coefficients using an exact full-rank solve.
3. `../composition/verify_mixed_orbits.py` verifies actual sparse-word
   permutation symmetries and evaluates every resulting orbit, without
   sampling. For the twenty-copy witness, 1,386 exact representatives cover
   all 3,486,784,401 physical basis states. It also checks a coefficient
   perturbation is rejected. Its receipt covers copies 4, 7, 12, 17, and 20.
4. `../audit/emit_m7_certificate.py` programmatically emits a standalone
   Lean certificate for the seven-copy finite amplitude identity. The
   receipt reports Lean 4.35.0 success using kernel-checked `decide`, without
   `native_decide`. This is a task-specific emitter, separate from the
   Encabulator's existing recurrence emitter. It does not itself formalize
   the definition of stabilizer rank or the stabilizer status of the atoms.
5. `rank2_certificate.py` separately replays the compact rank-two constructions
   by complete formal-subset checks. These compact certificates are exact
   mathematical certificates, not Lean theorems.

The independent receipts bind to SHA-256 hashes of the final witness files.
The final seven-copy hash is
`f2c42f9bfa77a13025e847a6d7122543026863b194079ce9ffaf807dde2c51d5`;
the twenty-copy hash is
`77aedf2ba16de33e28285e4f7df4c1d9408cc36c85ca028d0979a24a419359e5`.

## Files and replay

Run commands from this directory. Python 3 and NumPy are required for the
rank-two search; the explicit witness generator uses the standard library
and the supplied archive verifier. The expected package layout is
`inputs/norrell-product-stabilizer-rank-v1` beside `norrell_work`; alternatively
set `HUNT_ARCHIVE` to the archive's extracted directory.

```bash
python nested_witness.py
python rank2_certificate.py
```

These regenerate/replay the explicit mixed witnesses and compact rank-two
certificates. The first command includes all eighteen local identities and
exhaustive four- and seven-copy checks. Complete search replay is:

```bash
python code_phase_search.py
python mixed_phase_search.py
python mixed_pair_phase_search.py
python nested_blocks.py
python rank2_certificate.py
```

The longer mixed search is optional when replaying the supplied exact
certificates. It is necessary to independently reproduce the reported
7,654,420-configuration negative search result.

The sparse JSON format uses atom IDs `[P0,P1,P2,B]`. A term
`[[a,b],[atom_id,...]]` means coefficient `(a+b*omega)/denominator` times
the indicated tensor word. `raw_terms` records the number before
coalescing, and `rank_bound` records the number of distinct nonzero final
terms. The common denominator is a positive power of three.

Key files:

- `N-m*-mixed-upper-*.json`: complete exact sparse witnesses for copies
  4, 7, 12, 17, 20, and 23.
- `nested_witness.py`, `nested_witness_receipts.json`: explicit generator
  and initial exact replay receipts.
- `nested_blocks.py`, `nested_block_results.json`: mixed-block count search.
- `code_phase_search.py`, `rank2_phase_results.json`: pure triple code search.
- `mixed_phase_search.py`, `rank2_mixed_results.json`: mixed triple/single
  code search and exact minimum at each copy count.
- `mixed_pair_phase_search.py`, `rank2_pair_results.json`: further bounded
  code search with twisted pairs, with exact per-copy minima.
- `rank2_certificate.py`, `rank2_certificate_receipts.json`,
  `N-m*-rank2-upper-*-compact.json`: independent subset-cube replay,
  exact exponent comparisons, and compact constructions.

The parent report distinguishes these constructive improvements from the
unchanged asymptotic exponent and from the proof audit of the supplied paper.
