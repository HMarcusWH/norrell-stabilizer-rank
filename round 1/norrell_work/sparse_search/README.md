# Exact Norrell sparse-search experiments

This directory records research experiments run on 14 December 2026 against the supplied Norrell product-stabilizer construction. It contains two restricted impossibility results and an independent exact audit of six explicit upper-bound witnesses produced by the parallel mixed-block search.

The calculations use the actual Encabulator exact rational linear-algebra engine, `ObservationFactor` and `Span` in `companions/discovery/discover.py`. The Norrell-specific enumeration and the cyclotomic adapter are new code in this directory. They call the engine as a Python library, rather than passing these larger problems through its published command-line problem schema. No LLM is called by any script here. These are exact arithmetic results; this directory does not claim Lean compilation or kernel verification.

## Dependency and replay

The Encabulator source is pinned to commit `f8169b150b069919f16097961994059162c61d1e`. The imported `discover.py` must have SHA-256:

```text
163c05ac8d31b93261c0d9a2c884bd989cb9e1061d59d590e65302efd8429399
```

`encabulator_binding.py` checks that hash before importing it. An exported source copy is sufficient; a `.git` directory is unnecessary. The default location is `taskroot/vendor/encabulator`, where this directory is `taskroot/norrell_work/sparse_search`. Set `ENCABULATOR_ROOT` to use another copy. The archive defaults to `taskroot/inputs/norrell-product-stabilizer-rank-v1`, overridable by `NORRELL_ARCHIVE`. Mixed witness JSON defaults to the sibling `phase_search` directory, overridable by `NORRELL_WITNESSES`.

Python 3.10 or later and its standard library are sufficient. From the package root:

```bash
python3 norrell_work/sparse_search/replay.py
```

For a shorter replay that omits the already-recorded all-exact support pass and the full coordinate-fiber inventory:

```bash
python3 norrell_work/sparse_search/replay.py --quick
```

Each script writes its JSON receipt beside itself. Timings are descriptive and will vary by machine. The full original pass took approximately 18 seconds for all exact three-term systems and 10 seconds for all small coordinate fibers.

## Exact coefficient representation

Let

\[
A=(1,1,-2),\qquad B=(-1,-1,-1),\qquad
P_k=A+\omega^kB,\quad \omega^2+\omega+1=0.
\]

The four local atoms are `P0,P1,P2,B`, encoded by `0,1,2,3`. The supplied paper identifies them as scalar multiples of single-qutrit stabilizers. The vectors $A,B$ are linearly independent, so equality in their two-dimensional tensor basis proves equality in the original qutrit tensor space.

The Encabulator exact-complex profile uses Gaussian rational coordinates. It is not a native cube-root-of-unity field. These scripts instead use the rational engine and encode multiplication by $a+b\omega$ as

\[
\begin{pmatrix}a&-b\\b&a-b\end{pmatrix}.
\]

All matrix entries, coefficients, and certificates are integers or Python `Fraction` values. No floating-point tolerance determines a result.

## 1. Complete three-term dictionary lemma

**Result.** A tensor $A^{\otimes3}+\lambda B^{\otimes3}$ has a representation using at most three product terms from the four-atom dictionary only when

\[
\lambda\in\{1,\omega,\omega^2\}.
\]

Every such representation uses exactly three terms. There are nine possible supports, each a diagonal phase orbit

\[
\{P_a\otimes P_b\otimes P_c,
P_{a+1}\otimes P_{b+1}\otimes P_{c+1},
P_{a+2}\otimes P_{b+2}\otimes P_{c+2}\},
\]

with indices modulo 3 and all coefficients $1/3$. Its resulting phase is $\lambda=\omega^{a+b+c}$. Adding a common phase to $a,b,c$ leaves the same support, so $27/3=9$ supports remain.

### Why the enumeration is complete

There are $4^3=64$ product dictionary atoms. `local_three.py` enumerates all

\[
\binom{64}{3}=41,664
\]

three-element supports. It matches the first seven $(A,B)$-basis coordinates to those of $A^{\otimes3}$, leaving the eighth coordinate, $B^{\otimes3}$, free. Each support therefore gives seven equations over $\mathbb Q(\omega)$, represented as fourteen equations in six rational unknowns. The final coordinate determines $\lambda$.

A representation with one or two terms is included by extending its support to three distinct atoms and assigning zero coefficients to the additional terms. Every consistent support found has full column rank and three nonzero coefficients, so none yields a smaller representation.

Consistency and rank of a matrix over $\mathbb Q(\omega)$ are unchanged by extending the coefficient field to $\mathbb C$. Because every consistent system has full column rank, its coefficients and resulting $\lambda$ are uniquely fixed in $\mathbb Q(\omega)$. Arbitrary complex coefficients cannot yield additional phases.

### Exact receipts

| Quantity | Modular-screen run | All-exact replay |
|---|---:|---:|
| Supports enumerated | 41,664 | 41,664 |
| Systems solved by Encabulator | 2,802 | 41,664 |
| Exact inconsistent systems | 2,793 | 41,655 |
| Exact consistent supports | 9 | 9 |
| Distinct resulting phases | 3 | 3 |
| Encabulator rational operations | 664,531 | 17,327,310 |

For every exact inconsistent system, the code independently checks the returned left-annihilator $y$: $yM=0$ and $yb\ne0$, using ordinary `Fraction` arithmetic. Every accepted representation is also recomputed directly in all eight cyclotomic tensor coordinates.

The optional screening prime is 1009, with cube root 374. A modularly inconsistent system is discarded **only** if its three columns retain full rank modulo 1009. A nonzero augmented $4\times4$ minor then proves inconsistency in characteristic zero. All 2,793 modular rank-deficient systems are sent to the exact engine. This avoids treating a denominator or rank degeneration modulo the prime as an impossibility proof. The separate all-exact replay bypassed every modular rejection and confirmed zero false negatives.

Files: `local_three.py`, `local_three_results.json`, `local_three_all_exact_results.json`.

## 2. Consequence for Hunt's 10,552-term witness

`local_fibers.py` generates the supplied $m=21,t=7,s=0$ witness and examines every subset of one, two, or three coordinates: 1,561 subsets in total.

A **fiber** consists of terms with the same atom word outside the selected coordinates. Replacing a fiber means preserving that outside word while expressing its local tensor with fewer dictionary terms. This is a precisely bounded local move; cancellations between different outside words are outside its scope.

| Selected coordinates | Number of subsets | Largest fiber |
|---|---:|---:|
| Any one coordinate | 21 | 1 |
| Any two coordinates | 210 | 1 |
| Three coordinates other than an original triple block | 1,323 | 1 |
| One of the seven original triple blocks | 7 | 4 |

On each original triple block, there are 1,215 fibers of size one, 2,187 of size three, and 694 of size four. Their term counts sum to

\[
1215+3(2187)+4(694)=10552.
\]

The three-term fibers are nonzero multiples of the phase tensors in the lemma. Each phase occurs in 729 fibers. The lemma therefore proves that their three terms cannot be reduced to two.

For a four-term correction fiber with $u$ all-$B$ blocks outside the selected triple, its tensor is a nonzero scalar multiple of

\[
c_u A^{\otimes3}+(c_u+c_{u+1})B^{\otimes3},
\qquad
c_u=-\sum_{\substack{3\le r\le u\\3\mid r}}\binom ur(-1)^{u-r}.
\]

The possible normalized ratios are:

| Outside $B$ blocks $u$ | $c_u$ | $c_{u+1}$ | $\lambda=(c_u+c_{u+1})/c_u$ | Fibers per triple |
|---:|---:|---:|---:|---:|
| 3 | −1 | 4 | −3 | 540 |
| 4 | 4 | −10 | −3/2 | 135 |
| 5 | −10 | 19 | −9/10 | 18 |
| 6 | 19 | −28 | −9/19 | 1 |

None is a cube root of unity. By the lemma, none of these four-term fibers has a replacement with at most three terms from the same dictionary.

Thus this witness cannot be shortened by an individual fixed-outside-word fiber replacement on at most three coordinates. This is not a global stabilizer-rank lower bound, and it does not exclude moves on more coordinates, moves coupling several outside words, or use of additional stabilizer atoms.

Files: `local_fibers.py`, `local_fiber_results.json`.

## 3. A compact full-permutation-orbit obstruction

Consider decompositions formed from complete permutation orbits of four-atom words, with the same coefficient on every term of a chosen orbit. An orbit with counts $n=(n_0,n_1,n_2,n_B)$, summing to $m$, costs

\[
C(n)=\frac{m!}{n_0!n_1!n_2!n_B!}
\]

distinct product terms. Its symmetric tensor is represented, up to a nonzero normalization factor, by

\[
q_n(z)=z^{n_B}\prod_{k=0}^2(1+\omega^kz)^{n_k}.
\]

The target $A^{\otimes m}$ corresponds to the constant polynomial 1.

The Encabulator span search at $m=21$ showed that every orbit of individual cost less than 20,349 is insufficient even when all such orbits are allowed together with arbitrary coefficients. This gives a lower bound of 20,349 terms within this orbit ansatz, already larger than Hunt's 10,552 terms. It explains why forcing full coefficient symmetry is an unpromising route here.

### Short exact proof

Write $f_j=[z^j]f(z)$. Define the integer linear functional

\[
L(f)=-705432f_0+2652f_3-130f_6+24f_9-12f_{12}+13f_{15}.
\]

First, $L(1)=-705432\ne0$. Second, for $j=0,1,2,3,4$, the five integer identities

\[
\sum_{r\in\{0,3,6,9,12,15\}}L_r\binom{17}{r-j}=0
\]

hold, where out-of-range binomial coefficients are zero. Since all selected exponents $r$ are divisible by 3,

\[
L\bigl(z^j(1+\omega^kz)^{17}\bigr)
=\omega^{-kj}\sum_rL_r\binom{17}{r-j}=0.
\]

Therefore $L$ annihilates every degree-21 polynomial divisible by any $(1+\omega^kz)^{17}$. It also annihilates every polynomial divisible by $z^{17}$, because it uses coefficients only through degree 15.

Finally, an orbit costing less than

\[
\binom{21}{5}=20349
\]

must have some count at least 17. To see this, among four nonnegative counts summing to 21 and bounded above by 16, the factorial denominator is maximized at $(16,5,0,0)$, up to permutation: shifting mass toward a larger count increases the factorial product until that count reaches 16. Thus all counts at most 16 force a multinomial cost of at least $\binom{21}{5}$.

Every cheaper orbit therefore has one of the factors just annihilated by $L$. Any linear combination of cheaper orbits has $L=0$, while the target has $L\ne0$. This proves the claimed obstruction without relying on search heuristics.

`verify_symmetric_certificate.py` checks the five binomial identities, enumerates all 2,024 orbit-count tuples, and independently evaluates $L$ on each of the 92 cheaper orbit polynomials. It uses only integer arithmetic and does not import Encabulator. The longer span searches and their exact dual certificates are also retained.

This statement permits arbitrary coefficients across orbits, but requires equal coefficients within each complete orbit and the four-atom dictionary. It does not impose a lower bound on unrestricted product-stabilizer or entangled-stabilizer decompositions.

Files: `symmetric_orbits.py`, `symmetric_orbit_results.json`, `orbit_threshold.py`, `orbit_threshold_results.json`, `verify_symmetric_certificate.py`, `symmetric_certificate_results.json`.

## 4. Independent audit of the mixed-block improvements

The parallel search found explicit witnesses using phase-twisted blocks. The key pair identity, independently checked here, is

\[
A^{\otimes2}-\omega^kB^{\otimes2}
=\frac{(1-\omega)P_{1+2k}^{\otimes2}+(2+\omega)P_{2+2k}^{\otimes2}}3.
\]

If $Z_3(k)=A^{\otimes3}+\omega^kB^{\otimes3}$, the quintuple identity is

\[
A^{\otimes5}+\omega^kB^{\otimes5}
=\frac13\sum_{u=0}^2 Z_3(u)\otimes P_u\otimes P_{u+k}.
\]

Expanding each $Z_3$ into its three product terms yields nine terms. The adapter independently derives 18 primitive identities: block sizes 1, 2, 3, 4, 5, and 7, each in all three phases. It solves every primitive support through the pinned Encabulator and verifies the supplied coefficients directly.

For arbitrary formal $X_i,Y_i$, the composition uses

\[
\prod_i X_i
=\frac13\sum_{k=0}^2\prod_i(X_i+\omega^kY_i)
+\sum_{\substack{T\subseteq[n]\\|T|\ge3}}c_{|T|}
  \prod_{i\in T}Y_i\prod_{i\notin T}(X_i+Y_i).
\]

The verifier expands every one of its $2^n$ formal coefficients. It then independently rebuilds the entire product-atom coefficient map with rational cyclotomic coefficients and compares every entry to each supplied JSON witness. It imports neither the mixed-block generator nor the supplied Hunt verifier.

| Copies $m$ | Explicit product terms | Block sizes | Exact audit |
|---:|---:|---|---|
| 4 | 7 | 2, 1, 1 | Full support solve; all 81 physical amplitudes |
| 7 | 26 | 3, 2, 1, 1 | Full support solve; all 2,187 physical amplitudes |
| 12 | 231 | 3, 3, 3, 2, 1 | Every primitive tensor coordinate, all 32 formal coefficients, full witness map |
| 17 | 2,046 | 3, 3, 3, 3, 3, 2 | Every primitive tensor coordinate, all 64 formal coefficients, full witness map |
| 20 | 7,671 | 3, 3, 3, 3, 3, 3, 2 | Every primitive tensor coordinate, all 128 formal coefficients, full witness map |
| 23 | 27,838 | 3, 3, 3, 3, 3, 3, 5 | Every primitive tensor coordinate, all 128 formal coefficients, full witness map |

For $m=7$, the support-only Encabulator solve has 256 rational rows and 52 rational columns, full rank 52. Its unique solution reproduces all 26 witness coefficients. The subsequent physical-coordinate check uses a separate direct cyclotomic arithmetic route. The larger cases have exact structural proofs; their verification here does not depend on coordinate samples or probabilistic probes.

The receipt binds each witness to its SHA-256 hash. These are explicit upper bounds, not proofs of optimality or novelty, and this directory makes no claim that they improve the best asymptotic exponent.

Files: `verify_mixed_witnesses.py`, `mixed_witness_independent_results.json`; witness files are in the sibling `phase_search` directory.
