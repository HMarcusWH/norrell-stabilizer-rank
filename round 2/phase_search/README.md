# Signed phase-code extension: bounded results

## Outcome

This track found **no improved generic phase-code upper bound**. It evaluated
57,114,501 parameter configurations across four bounded domains, including
both `h` and `-h` in the same ternary code. The comparison used the previous
campaign's exact tensor envelope and the exponent benchmark
`log_3(10552)/21`. Every saved minimum also fails the exact integer test
`rank_bound^21 < 10552^copies`.

This is a statement about the counts produced by these constructions. It is
**not** an impossibility theorem for all stabilizer decompositions, all phase
codes, or all cancellations within the scanned codes. In particular, a
generic upper count above the benchmark does not establish that the fully
merged coefficient map is above it. The separate block-search track's fiber
refinements may lower such counts.

## Search domains and measured work

Every rank-two scan uses the eight columns
`(1,0),(2,0),(0,1),(0,2),(1,1),(2,2),(1,2),(2,1)`.
Only configurations occupying at least two projective directions are admitted.

| Scan | Exact bounded domain | Parameter evaluations | CPU seconds | Wall seconds |
|---|---|---:|---:|---:|
| Signed rank two | 0–5 triples per oriented column; at most 24 triples | 1,379,021 | 0.188 | 0.190 |
| Signed rank two with pair/single | 0–3 triples per column; 1–18 triples total; at most one pair and one single, each in any column | 5,209,380 | 0.431 | 0.432 |
| Rank three | Three mandatory basis columns, each with 1–8 triples; two distinct additional columns chosen from the 20 nonzero vectors outside the three basis lines, each with 0–8 triples; at most 30 triples | 7,503,100 | 1.543 | 1.257 |
| One inherited primitive | 0–4 triples per column; one additional primitive in any column; 1–24 triples total, or 1–23 for the size-23 primitive | 43,023,000 | 2.377 | 2.163 |
| **Total** | | **57,114,501** | **4.539** | **4.041** |

The inherited primitive sizes are
`1,2,4,5,7,8,10,11,13,16,17,19,20,23`. Their costs and nonzero `Y` multipliers
are copied into `macro_rank2_results.json`, with the SHA-256 of
`../block_search/inherited_block_results.json`. This track reuses their
certificates; it does not claim their discovery as a phase-code result.

Timings are process and elapsed measurements for these scans, not a
controlled comparison of RACR against another controller. NumPy may use
multiple threads. They exclude the separate validation work and do not
support a speedup claim.

### Duplicates and uniqueness

The total above counts parameter evaluations, not equivalence classes of
mathematical codes. Removing exact repeated labelled block-column multisets
leaves **54,451,833** distinct multisets:

* Rank-three zero-multiplicity extra columns cause 1,569,528 repetitions.
  Its 7,503,100 evaluations represent 5,933,572 multisets:
  `512 + 20*4091 + 190*30796` for zero, one, or two occupied extra columns.
* The mixed scan repeats 64,260 configurations from the pure scan.
* The one-primitive scan repeats 1,028,880 mixed-scan configurations using
  only a size-one or size-two additional block.

No quotient by `GL(2,3)`, `GL(3,3)`, global sign, or coordinate permutation is
claimed. Equivalent codes can therefore occur among those 54,451,833
labelled multisets. `campaign_summary.json` records this accounting.

## Exact construction and what the count means

Let `Z_i(k)=X_i+omega^k Y_i`, where a local primitive supplies a product-atom
decomposition of `Z_i(k)` of cost `p_i`. For columns `h_i` in `F_3^r`, average
the product of `Z_i(z.h_i)` over all `3^r` characters `z`. Correct it by terms
`Y_T Z_(not T)(0)` with coefficient

```
c_H(T) = (-1)^|T| - 3^(-r) * sum_z product_(i in T)(omega^(z.h_i)-1).
```

The empty-set coefficient is zero. Expanding in independent formal `X_i,Y_i`
shows that this gives exactly `product_i X_i`. The generic upper count is

```
3^r * product_i p_i + sum_(T: c_H(T) != 0) product_(i not in T) p_i.
```

The implementation obtains all correction counts by an exact binomial
transform of the coefficient-support array. Adding a local cost-`p` block
uses the finite difference `R(n+1)+(p-3)R(n)`. Local nonzero scalar multiples
of `Y` affect coefficients but not this generic support count.

Pure triple blocks have disjoint local phase supports. With a full-rank code,
the outer phase is recoverable from the atom word; the pure-triple support
counts have no duplicate atom words. Pair and inherited-macro counts are
valid upper bounds before merging possible repeated words or cancellations.

## Validation and the actual Encabulator calls

`signed_phase.py` loads the pinned upstream `companions/discovery/discover.py`
and checks its SHA-256 before calling its `Span.insert` and `Work.dot` APIs.
The pinned checkout is commit
`f8169b150b069919f16097961994059162c61d1e`; the source hash is
`163c05ac8d31b93261c0d9a2c884bd989cb9e1061d59d590e65302efd8429399`.

The engine certifies that the rational Fourier matrices have full ranks 9
and 27 and checks their action on every nonzero group shift. The receipts in
`fourier_intertwining_certificate.json` report:

| Phase rank | Rational dimension | Shift operators | Exact residual entries | Native engine operations |
|---|---:|---:|---:|---:|
| 2 | 9 | 8 | 648, all zero | 1,538 |
| 3 | 27 | 26 | 18,954, all zero | 37,323 |

A deliberately incorrect Gaussian multiplication rule fails on 144 and
4,212 observed residual entries, respectively. The correct Eisenstein rule
has zero residual on the same observations. This is a local negative
control; it is not evidence that an adaptive controller outperformed a
baseline. The Fourier representation is lossless, with no reduction of its
9- or 27-dimensional state space.

`audit_selected.py` is an independent arithmetic route: Python arbitrary-
precision integers, direct character sums, explicit imaginary-residual
checks, and direct binomial weighting. It imports neither the NumPy
transform nor the finite-difference routine. **All 165 saved minima pass**,
covering 48,924 distinct coefficient queries. Its CPU time was 1.954 seconds;
its elapsed time was 1.957 seconds. Receipts are in
`selected_candidate_audit.json`.

For all six saved pair minima with at most 12 copies, the audit additionally
generates the entire product-atom map, merges repeated atom words, removes
zero coefficients, and checks every one of the `2^m` formal A/B tensor
coefficients. The resulting explicit witnesses are `pair-dedup-m*.json`.
Two counts improve after merging: 54 to 27 at five copies and 162 to 81 at
eight copies. Both remain above the previous bounds of 10 and 36. No zero
coefficients were removed in these six witnesses. Larger pair and macro
maps were not fully expanded.

These are new adapters using upstream exact rational APIs. This phase-search
adapter does not emit Lean or claim a Lean theorem about stabilizer rank.
The separate campaign audit supplies the inherited local-identity checks.

## Search stages, trust bounds, and stopping rules

The stages are: inspect primitive provenance and cheap code-rank/domain
conditions; compute exact coefficient support; compute exact construction
counts; compare with the stored envelope using integers; independently
audit the saved minima; fully expand the six bounded pair examples.
Batch traces are embedded in every result JSON.

The integer trust region is explicit. Character-power coordinates fit in
`int64` throughout each coefficient cube; even a conservative factor-two
bound for Eisenstein coordinates fits easily. Selected pure and mixed
transform outputs depend only on indices whose total is at most 30, and
`4^30 + 3^33 < 2^63`. The transform is lower triangular: unused high-total
cube entries may overflow, but they cannot contribute to an admitted
lower-total output. For the macro difference, the additional cost factor
is included in the integer bound. The size-23 primitive fails the requested
24-triple guard, so its admitted limit is reduced to 23 and that change is
logged. All selected minima were then rechecked with unbounded integers.

Invalid-rank configurations and unsafe integer totals are excluded by
explicit mathematical or arithmetic conditions. The search ends at the
declared multiplicity and block-count budgets. Choosing not to expand a
large coefficient map is a budget decision, not a proof that cancellation
cannot help. The result therefore does not close that search route.

## Reproduction

Python 3 and NumPy are required. Set `ENCABULATOR_ROOT` to the pinned checkout
and `NORRELL_BASELINE` to the previous campaign directory. Retain the sibling
`block_search/inherited_block_results.json` file. From this directory run:

```bash
python signed_phase.py
python signed_phase.py --mixed
python rank_three.py
python macro_rank2.py
python audit_selected.py
```

`campaign_summary.json` identifies the result files, their hashes, counts,
and exact duplicate accounting. Source changes are confined to this new
adapter directory; the previous package and Encabulator checkout are read-only.
