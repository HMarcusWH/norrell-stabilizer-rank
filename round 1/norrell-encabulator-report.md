# Norrell stabilizer-rank investigation with the Riemann Encabulator

**Research campaign: 14 December 2026**

## Outcome

The campaign reproduced the supplied construction, obtained six sharper finite-copy upper bounds relative to a stated tensor-product baseline, generated and compiled new Lean certificates, and established several restrictions on possible improvements.

The best asymptotic exponent found remains

\[
\gamma_N^{\rm prod}\le
\frac{\log_3(10552)}{21}
\approx0.4015485973468767.
\]

That bound is the supplied result of Chris Hunt. None of the new constructions in this campaign improves it.

The finite-copy improvements are constructive and supported by exact certificates. They are upper bounds: this work does not prove that the resulting term counts are minimal. Their priority in the wider literature has not been established.

## 1. Six finite-copy improvements

Let \(N=(1,1,-2)/\sqrt6\). The number in each column is an upper bound on the number of pure single-qutrit product stabilizer terms needed to express \(N^{\otimes m}\).

| Copies \(m\) | Baseline tensor upper bound | Campaign construction | Reduction | Construction |
|---:|---:|---:|---:|---|
| 7 | 28 | **26** | 7.1429% | Triple, pair, two singles |
| 12 | 252 | **231** | 8.3333% | Three triples, pair, single |
| 17 | 2,224 | **2,046** | 8.0036% | Five triples, pair |
| 20 | 8,350 | **7,671** | 8.1317% | Six triples, pair |
| 23 | 28,810 | **27,838** | 3.3738% | Six triples, quintuple |
| 33 | 2,405,635 | **2,383,468** | 0.9215% | Rank-two ternary phase projector |

The baseline is the best tensor combination of the original Hunt family for block sizes through 100, together with the known one-copy two-term and four-copy seven-term product bounds. It is stronger than comparing only against the raw two-parameter formula. For example, 252 at twelve copies comes from \(7\cdot36\), while 8,350 at twenty copies comes from \(835\cdot10\).

The four-copy seven-term block was independently regenerated and verified here. It is a known result, not one of the six improvements claimed against this baseline.

The first five improved constructions have complete, explicit coefficient lists in JSON. The 33-copy result has a compact exact construction and complete formal-coefficient certificate; its 2,383,468 product terms need not be materialized as a huge list.

### The key additional block

Use the unnormalized vectors

\[
A=(1,1,-2),\qquad B=(-1,-1,-1),\qquad
P_k=A+\omega^kB,
\]

where \(\omega^2+\omega+1=0\). The supplied paper establishes that \(B,P_0,P_1,P_2\) are nonzero scalar multiples of single-qutrit stabilizers.

The useful pair identity is

\[
\boxed{
A^{\otimes2}-\omega^kB^{\otimes2}
=\frac{(1-\omega)P_{1+2k}^{\otimes2}
 +(2+\omega)P_{2+2k}^{\otimes2}}3,
}
\]

with subscripts taken modulo three. It supplies a two-copy phase-twisted block at a cost of two product terms.

Hunt's triple block supplies

\[
Z_3(k)=A^{\otimes3}+\omega^kB^{\otimes3}
=\frac13\sum_{u=0}^2
P_u\otimes P_u\otimes P_{u+k}.
\]

Both fit the same abstract form \(Z_i(k)=X_i+\omega^kY_i\). For the pair, \(Y_i=-B^{\otimes2}\); for the triple, \(Y_i=B^{\otimes3}\). This sign difference is compatible with the general inclusion-exclusion identity.

If block \(i\) has product-term cost \(r_i\), the common construction has the upper bound

\[
3\prod_i r_i+
\sum_{\substack{T\subseteq[n]\\|T|\ge3}}
\prod_{i\notin T}r_i.
\]

For seven copies the costs are \(3,2,1,1\). The outer phase average costs \(3\cdot3\cdot2=18\). The corrections of subset size three contribute \(3+2+1+1=7\), and the all-four correction contributes one. The total is **26**.

The quintuple used at 23 copies is

\[
A^{\otimes5}+\omega^kB^{\otimes5}
=\frac13\sum_{u=0}^2Z_3(u)\otimes P_u\otimes P_{u+k},
\]

which expands into nine product terms. With six triple blocks and this quintuple, the outer contribution is 19,683 terms and the corrections contribute 8,155, giving **27,838**.

All primitive identities used in the search—sizes 1, 2, 3, 4, 5, and 7, in each of three phases—were explicitly checked. Their costs are respectively 1, 2, 3, 7, 9, and 27. The size-four primitive has \(Y=-4B^{\otimes4}\); its coefficient is part of the identity, not silently replaced by one.

### The 33-copy phase construction

The second search replaces a single common phase with a two-dimensional character average over \(\mathbb F_3^2\). Eleven triple blocks receive column labels: four \((0,1)\), four \((1,1)\), and three \((1,2)\).

Averaging over the nine phase vectors retains precisely the subsets whose labels sum to zero. Boolean Möbius inversion computes exact corrections for those retained subsets. This gives

\[
1,594,323\text{ outer terms}
+789,145\text{ correction terms}
=2,383,468.
\]

The certificate checks every one of the \(2^{11}=2,048\) formal block monomials by independent subset inversion and exact root-of-unity arithmetic. The triple identities then turn that formal identity into a product-stabilizer construction.

## 2. What was verified

The input ZIP's fourteen listed SHA-256 checksums passed. A fresh run of the supplied standalone verifier passed all available tests. Its optional audit of the separate upstream five-copy witness was skipped because that additional input was not supplied.

The campaign then verified its own results through independent implementations:

| Result | Verification performed |
|---|---|
| Six primitive block types, all three phases | Exact tensor-coordinate identities; independently solved through Encabulator's rational algebra |
| Seven-copy, 26-term witness | Exact support solve, all 2,187 physical amplitudes, independent orbit replay, and Lean amplitude certificate |
| Twelve-, seventeen-, and twenty-copy witnesses | Every formal composition coefficient, complete reconstruction of each flat coefficient map, and independent lossless orbit evaluation |
| Twenty-three-copy witness | Every primitive tensor coordinate, all 128 formal block coefficients, complete reconstruction of all 27,838 term coefficients |
| Thirty-three-copy construction | All 2,048 formal coefficients, two independent integer/cyclotomic formulations, exact support count |
| Three recurrence laws | Encabulator discovery, all-time model verification, minimality checks, and programmatically emitted Lean proofs |
| Original family optimum | Forty-four exact finite comparisons and a complete analytic proof of the infinite tail |

### Full coverage of the twenty-copy witness

Every atom has the same amplitude at qutrit basis digits zero and one. The verifier first checks that equality, then verifies each proposed symmetry against the actual flat term dictionary. Only after those checks does it reduce the basis-state space.

For twenty copies, twelve checked symmetry generators reduce all \(3^{20}=3,486,784,401\) qutrit basis states to 1,386 orbit representatives. Every representative is evaluated exactly. This is a lossless proof of coverage, not a random test of a billion-dimensional vector.

The implementation uses signed 64-bit arrays only after an arbitrary-integer bound proves that every intermediate arithmetic value and absolute sum fits. Deliberately corrupted coefficient controls are rejected.

### Exactly what Lean accepted

The new seven-copy file proves:

    theorem all_qutrit_amplitudes (x : Fin 2187) :
        evalAt x = (27 * norrellAt x, 0)

It embeds all 26 terms, uses explicit atom tables, and represents \(a+b\omega\) as integer pair \((a,b)\). It kernel-checks all 128 Boolean patterns specifying which sites have digit two, then applies that identity to every qutrit basis index. Additional theorems check the atom values, term count, word lengths, atom IDs, and nonzero coefficients.

Lean 4.35.0 accepted this file. The amplitude identity's axiom report contains only propositional extensionality. There is no admitted proof or native-evaluation axiom.

This is an exact amplitude certificate. The file does not import the original stabilizer predicates or rank definitions, so it is not itself a newly formalized theorem about product stabilizer rank. The mathematical rank bound follows by combining the verified identity with the paper's established stabilizer-atom facts.

Separately, Encabulator's existing emitter generated three recurrence proofs. Lean accepted those and a fourth, separately written modular nonvanishing lemma. Their axiom reports contain only propositional extensionality and quotient soundness.

The original paper's Lean 4.29.1 project was inspected but was not rebuilt in this campaign. Its supplied build receipts are preserved as author-provided evidence.

## 3. A tighter bound for every copy count

Write \(m=21q+r\), \(0\le r\le20\). Combining the 21-copy construction with the improved remainder blocks gives

\[
\boxed{
\chi_{\rm prod}(N^{\otimes m})
\le10552^q d_r
\le7671\,10552^{\lfloor m/21\rfloor}.
}
\]

Here

\[
(d_0,\ldots,d_{20})=
(1,2,3,4,7,10,16,26,36,64,92,139,231,323,556,835,
1211,2046,2881,4790,7671).
\]

The paper used the uniform remainder factor \(2^{20}=1,048,576\). Optimizing combinations of its existing finite blocks reduces that factor to 8,350. The new twenty-copy witness reduces it further to 7,671. The full reduction from the paper's coarse factor is approximately 136.69-fold; the new construction contributes an additional 8.13% reduction beyond the optimized old blocks.

This changes finite-size constants, not the asymptotic exponent.

The tensor-composition script also produces exact rational shortest-path certificates on residues modulo 21. Within the included finite generating set, they prove

\[
D_{m+21}=10552D_m\qquad(m\ge72).
\]

This is a statement about the optimal tensor combination of the available blocks. It is not a statement that actual stabilizer rank has that recurrence.

## 4. What the Encabulator established about the original family

The original correction sequence is

\[
c_n=-\sum_{\substack{3\le k\le n\\3\mid k}}
\binom nk(-1)^{n-k}.
\]

From a matrix model derived independently from these binomial residue sums, Encabulator inferred and verified

\[
c_{n+4}+4c_{n+3}+6c_{n+2}+3c_{n+1}=0.
\]

This law has minimal order four when starting at zero, and order three after shifting past the initial transient. A second independently derived counting model gave

\[
R_{n+4}-13R_{n+3}+63R_{n+2}
-135R_{n+1}+108R_n=0
\]

for the pure-triple counts \(R_n=R(n,0)\). All three native minimality checks passed; the corresponding leading Hankel determinants are exactly one. Corrupted-law controls failed as expected.

The recurrence and its residue model also give

\[
\boxed{c_n\equiv(-1)^n\pmod3,\quad n\ge3.}
\]

Thus no correction coefficient can vanish at a later degree. Searching farther along this sequence for a zero coefficient cannot shorten the original construction.

The bivariate count simplifies to

\[
18R(t,s)=18\,4^t2^s
-3^t\big[(t+3s)^2+5t+9s-36\big].
\]

This permits a short complete proof that the original family's unique best per-copy term count occurs at \((t,s)=(7,0)\). The proof checks the 44 pairs with \(1\le t+s\le8\) by integer comparisons and handles every larger pair analytically. The two necessary tail monotonicity differences become polynomials with positive coefficients after shifting to nonnegative variables.

The full derivation is included in the audit appendix. It explains why simply extending the original two-parameter scan cannot beat its 21-copy exponent; different constructions are required.

## 5. Restricted impossibility results

### Small local rewrites

The four-atom dictionary has \(4^3=64\) three-site product words. The exact search enumerated all \(\binom{64}{3}=41,664\) possible three-term supports.

The result is a complete dictionary lemma:

\[
A^{\otimes3}+\lambda B^{\otimes3}
\text{ has a representation with at most three such terms}
\]

only when \(\lambda\in\{1,\omega,\omega^2\}\). Exactly nine supports work. Each has three nonzero coefficients; the other 41,655 systems have independently replayed inconsistency certificates.

This rules out a precise local compression move on Hunt's 10,552-term witness. Its relevant four-term fibers have ratios

\[
-3,\quad-\frac32,\quad-\frac9{10},\quad-\frac9{19},
\]

none of which is a cube root of unity. Examining all coordinate subsets of size at most three confirmed that no individual fixed-outside-word fiber can be shortened by that move.

The restriction matters: this does not exclude moves coupling different outside words, larger coordinate sets, additional stabilizer atoms, or entangled stabilizers.

### Full permutation symmetry

Another search considered complete permutation orbits of four-atom words with equal coefficients inside each orbit. At 21 copies, every orbit costing less than 20,349 terms is annihilated by an explicit linear functional, while the target is not.

Writing \(f_j\) for the coefficient of \(z^j\), one such certificate is

\[
L(f)=-705432f_0+2652f_3-130f_6
+24f_9-12f_{12}+13f_{15}.
\]

The certificate has a short algebraic proof and an independent integer replay over all 2,024 orbit-count types. Consequently this fully symmetric coefficient ansatz cannot beat 10,552 at 21 copies.

This is a lower bound within that ansatz, not a general lower bound on product stabilizer rank. The target's symmetry does not imply that a sparsest decomposition must have symmetric coefficients and support.

## 6. Search scale, scope, and attribution

The bounded search included:

| Search | Scope and count |
|---|---|
| Rank-two ternary phase projectors with triple/single blocks | 7,654,420 configurations; at most 28 triples, four singles, 31 total blocks; at most 15 triples per oriented direction |
| Follow-on rank-two projectors allowing the new pair block | 9,938,160 configurations; at most 24 triples, two pairs, two singles; at most ten triples per oriented direction |
| Mixed primitive blocks | 144,945 configurations through 100 copies, with explicit per-type multiplicity limits |
| Initial pure-triple rank-two pass | 51,200 configurations; this domain is contained in the broader rank-two pass |
| Three-site sparse supports | 41,664 supports, each replayed by exact Encabulator elimination |

For the mixed-block scan, multiplicities in the ordered catalogue \((1,3,5,4,7,2)\) range over \(0\ldots6\), \(0\ldots23\), \(0\ldots11\), \(0\ldots3\), \(0\ldots5\), and \(0\ldots4\), with total copies at most 100. The phase scan uses one chosen orientation per projective direction; it does not enumerate every possible ternary code.

Every stored minimum at a fixed copy count was compared to the 21-copy benchmark using exact integer cross-powers, \(r^{21}\ge10552^m\). No asymptotic improvement was found in these searched domains. The follow-on pair-projector count search also found no count improving the extended tensor baseline. Its generic counts can overcount coincident terms, so that statement concerns the implemented counts rather than every possible deduplication. The search domains overlap; their configuration counts should not be added as a number of unique mathematical problems. Floating-point logarithms are used only for descriptive exponents and rankings, not to accept an identity.

The mathematical structures explored and the task-specific adapters were designed during this AI-assisted session. The Encabulator's actual contributions were exact rational elimination, span and obstruction certificates, recurrence discovery, all-time model checking, minimality checking, and deterministic Lean generation. The engine did not read the paper or independently choose every research direction.

The invoked arithmetic modules and existing proof emitter make no LLM calls. The AI supplies structured problems and research choices; the mathematical software executes its algorithms and produces checkable evidence. Successful blocks and certificates are retained in this package for subsequent reuse.

## 7. Code paths and reproducibility

The Encabulator revision used was:

**f8169b150b069919f16097961994059162c61d1e**

The three existing code paths central to this campaign are:

- [Exact algebra and span/observation certificates](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/f8169b150b069919f16097961994059162c61d1e/companions/discovery/discover.py).
- [Native recurrence discovery, verification, and minimality](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/f8169b150b069919f16097961994059162c61d1e/companions/theorems/src/lib.rs).
- [Programmatic Lean recurrence emitter](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/f8169b150b069919f16097961994059162c61d1e/research/theorems/formalize.py).

The seven-copy amplitude emitter is a new task-specific adapter in the package, separate from the existing recurrence emitter. The rational algebra classes are invoked as a library; the larger witness systems do not pass through the engine's smaller command-line schema.

The package contains the supplied input archive's contents, all new scripts, explicit and compact witnesses, generated Lean files, compiler receipts, exact matrices, negative controls, search results, and tensor-composition tables. Its README provides a verification replay and optional full-search replay. Every used Encabulator source file is pinned by SHA-256; engine checks require that pinned source dependency.

The assembled package was replayed from its delivery directory. All nine certificate stages passed, including the native recurrence checks and both new Lean files. The replay logs and per-stage exit codes are included.

Runtime versions used here were Python 3.12.16, NumPy 2.3.5, SymPy 1.14.0, Rust 1.94.0, and Lean 4.35.0. The Python-only certificate checks do not require Lean or Rust. The original paper's formalization targets Lean 4.29.1.

### Sources

1. Chris Hunt, *An explicit product stabilizer-rank family for the qutrit Norrell state giving \(\gamma_N<0.401549\), formalized in Lean 4*, 8 December 2026. Supplied paper and release archive; [DOI 10.5281/zenodo.24994447](https://doi.org/10.5281/zenodo.24994447). The paper is a preprint.
2. [Author's research page](https://research.cotw-comp.com/), checked 14 December 2026. It describes the 21-copy construction and its release.
3. [Submitted stabrank formalization, PR 228](https://github.com/unitaryfoundation/stabrank/pull/228), inspected 14 December 2026; it was open at inspection.
4. [Riemann Encabulator repository](https://github.com/HMarcusWH/Riemann-Encabulator-2), pinned revision above.
5. Prior finite constructions cited in the supplied paper: Labib–Russo, Pullagurla, and the Unitary Foundation stabrank project. The limited external lookup in this campaign does not establish priority for the six reported improvements.
