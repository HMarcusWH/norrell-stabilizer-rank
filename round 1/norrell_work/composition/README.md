# Exact tensor composition and independent orbit verification

## What this directory adds

The phase search constructs finite upper bounds. Tensor submultiplicativity then combines those constructions: a bound of \(a\) terms on \(j\) copies and \(b\) terms on \(k\) copies gives a bound of \(ab\) terms on \(j+k\) copies.

The baseline here contains every original Hunt family count with \(1\le 3t+s\le100\), the one-copy two-term decomposition, and the known four-copy seven-term product decomposition. The four-copy bound was independently reconstructed as a mixed-block witness in this campaign. The extended set also includes the explicit mixed-block witnesses and the independently certified compact rank-two constructions.

No value below is a lower bound on actual stabilizer rank. Optimality refers only to the tensor closure of this finite generating set.

## Exact dynamic program

Let \(b_k\) be the best included primitive upper bound for \(k\) copies. Compute

\[
D_0=1,\qquad
D_m=\min_{1\le k\le\min(m,100)}b_kD_{m-k}.
\]

All values and comparisons are arbitrary-precision integers. The script records a block partition attaining every value, checks its product, and checks every Bellman inequality. The CSV files contain all values through 1,000 copies.

Selected improvements over the baseline tensor closure are:

| Copies | Baseline | Extended | Fewer terms |
|---:|---:|---:|---:|
| 7 | 28 | 26 | 7.1429% |
| 12 | 252 | 231 | 8.3333% |
| 17 | 2,224 | 2,046 | 8.0036% |
| 20 | 8,350 | 7,671 | 8.1317% |
| 23 | 28,810 | 27,838 | 3.3738% |
| 33 | 2,405,635 | 2,383,468 | 0.9215% |

These are comparisons against the stated input constructions, not claims about the complete literature.

## A tighter all-copy remainder bound

For \(m=21q+r\), \(0\le r\le20\), the extended remainder bounds are

\[
(d_0,\ldots,d_{20})=
(1,2,3,4,7,10,16,26,36,64,92,139,231,323,556,835,
1211,2046,2881,4790,7671).
\]

Consequently

\[
\chi_{\rm prod}(N^{\otimes m})
\le10552^q\,d_r
\le7671\,10552^{\lfloor m/21\rfloor}.
\]

The paper used the uniform factor \(2^{20}=1,048,576\). Tensor optimization of its existing finite blocks alone lowers that uniform factor to 8,350. The new 20-copy witness lowers it further to 7,671. The full reduction from the paper's deliberately coarse factor is approximately \(136.69\)-fold, but most of it comes from optimizing known remainder blocks. The new witness gives an additional \(8.13\%\) reduction from 8,350.

The asymptotic exponent is unchanged. This corollary follows from the verified finite constructions and submultiplicativity; it has not been added to the original stabilizer-rank Lean development.

## An exact eventual-periodicity certificate

Set \(G=10552\). Give a block of size \(k\) and count \(b_k\) the positive rational cost

\[
w_k=\frac{b_k^{21}}{G^k}.
\]

Each included block satisfies \(w_k\ge1\). On residues modulo 21, adding a block moves \(r\) to \(r+k\) and multiplies cost by \(w_k\). Multiplicative Dijkstra computes a rational potential \(p_r\) for each residue. The output independently verifies all 2,100 inequalities

\[
p_{(r+k)\bmod21}\le p_rw_k,
\]

and records an actual seed composition attaining every \(p_r\).

Any tensor composition of size \(m\) and term count \(C\) therefore obeys

\[
\frac{C^{21}}{G^m}\ge p_{m\bmod21}.
\]

For a seed of size \(n_r\), adding any number of 21-copy blocks preserves that normalized cost. Hence, whenever \(m\equiv r\pmod{21}\) and \(m\ge n_r\), the seed plus those blocks attains the best possible count within this generating set.

The largest seed size is 80 for the baseline and 72 for the extended set. Thus the extended closure satisfies \(D_{m+21}=10552D_m\) for every \(m\ge72\). This is supported by a general rational certificate, not inferred merely from observing a repeating finite table.

## Independent lossless verification of the flat witnesses

The verifier in this directory imports neither the phase-search generator nor Hunt's verifier. It reads the literal coefficient pairs and product words in the JSON witnesses and uses a separately written table of the four physical qutrit atoms.

All atoms have identical values at basis digits 0 and 1, so only the set of sites with digit 2 matters. The verifier then checks each claimed generating permutation against the entire coefficient dictionary before using it. Those generators swap the first two sites inside each triple, the sites inside the symmetric pair, and identical whole blocks. One representative of every resulting orbit is evaluated.

| Copies | Terms | Representatives evaluated | Qutrit basis states covered |
|---:|---:|---:|---:|
| 4 | 7 | 9 | 81 |
| 7 | 26 | 54 | 2,187 |
| 12 | 231 | 336 | 531,441 |
| 17 | 2,046 | 756 | 129,140,163 |
| 20 | 7,671 | 1,386 | 3,486,784,401 |

This is lossless coverage, not a random-probe test. The 23-copy witness has a separate exact structural replay in the sparse-search directory.

Arithmetic represents \(a+b\omega\) as integer pair \((a,b)\), with

\[
(a,b)(c,d)=(ac-bd,\;ad+b(c-d)).
\]

Before using NumPy signed 64-bit operations, the verifier proves an integer bound on every intermediate coordinate and absolute total. Each atom multiplication increases the maximum coordinate bound by at most three. It checks

\[
3^m\sum_{\rm terms}\max(|a_j|,|b_j|)<2^{63}.
\]

This also controls the intermediate additions in the displayed multiplication formula. A deliberately corrupted coefficient is rejected for every witness. The receipt records the bound and source-file hash.

## Reproduction

From the package root:

    python norrell_work/composition/verify_mixed_orbits.py
    python norrell_work/composition/tensor_envelope.py --out norrell_work/composition/baseline
    python norrell_work/composition/tensor_envelope.py --out norrell_work/composition/extended --witness-dir norrell_work/phase_search

The orbit verifier needs NumPy. The tensor-composition script uses only the Python standard library. The tensor script accepts already certified primitive bounds; run the witness/certificate verifiers first when independently reproducing the campaign.
