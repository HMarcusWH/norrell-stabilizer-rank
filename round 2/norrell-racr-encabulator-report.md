# Norrell states with RACR and the Riemann Encabulator — round two

**Completed 14 December 2026.** This report accompanies the complete research package and the supplied RACR paper.

## Result

The campaign produced five explicit improvements to the previous Norrell product-state decompositions, additional larger constructions through two generations of certified reuse, and a working residual-aware routing prototype. The strongest existing asymptotic exponent remains unchanged. The controlled routing experiment did not establish a consistent RACR speedup over an efficient modular-first baseline.

The five directly improved full witnesses are:

| Copies of the Norrell state | Previous certified upper bound | New certified upper bound | Terms removed |
|---:|---:|---:|---:|
| 11 | 139 | **138** | 1 |
| 12 | 231 | **230** | 1 |
| 13 | 323 | **322** | 1 |
| 16 | 1,211 | **1,198** | 13 |
| 19 | 4,790 | **4,684** | 106 |

The previous column refers to the supplied campaign's bounds. This work does not establish priority against the entire literature or optimality of the new ranks. The explicit witness files and independent checks are in [block_search](block_search/README.md) and [the witness audit](audit/fiber_witnesses/receipt.json).

Combining the new witnesses and inherited primitives with the previous catalogue improves **59 of the bounds at sizes 1–100**, and **659 at sizes 1–1,000**. These are consequences of a finite set of constructions and tensor composition; they are not 659 independent theorem discoveries. The full values and decompositions are in [the final envelope](block_search/tensor_envelope_final.csv).

## 1. Inputs, baseline, and mathematical target

The campaign used the supplied [RACR paper](inputs/racr-paper.pdf) and the [previous research archive](inputs/previous-campaign.zip). The reuploaded archive matched the previous local deliverable byte for byte. All 98 entries in its file manifest matched, and all nine previous verification stages passed in an isolated replay. The receipts are retained in [the input audit](audit/baseline_input_integrity.json) and [baseline replay logs](audit/baseline_replay_logs/summary.json).

The engine was pinned to commit `f8169b150b069919f16097961994059162c61d1e`. The used source hashes and observed toolchain versions are recorded in [source dependencies](SOURCE_DEPENDENCIES.json). The engine checkout remained unchanged.

We use unnormalized vectors

\[
A=(1,1,-2),\qquad B=(-1,-1,-1),\qquad
P_k=A+\omega^kB,\quad \omega^2+\omega+1=0.
\]

The normalized Norrell state is proportional to \(A\). Each of the four atoms \(P_0,P_1,P_2,B\) is proportional to a qutrit stabilizer state. A decomposition of \(A^{\otimes m}\) into \(r\) products of these atoms therefore gives the constructive upper bound

\[
\chi(N^{\otimes m})\le r.
\]

All amplitude calculations are exact in \(\mathbb Q(\omega)\), with integer pairs after denominators are cleared. The rational solver sees the representation

\[
a+b\omega\ \longmapsto
\begin{pmatrix}a&-b\\b&a-b\end{pmatrix}.
\]

This matters because Gaussian complex arithmetic has a different multiplication law. The campaign explicitly tested and rejected that wrong-field shortcut.

## 2. The mathematical improvement: a reusable local identity

The successful search examined coordinated conditional pieces of a larger decomposition. It kept the outside atom word fixed and changed a small pair of internal blocks. This made a potentially enormous tensor identity an exact problem in four formal coordinates.

Write \(Z_i(k)=X_i+\omega^kY_i\). The useful identity is

\[
\begin{aligned}
&a\,Z_1(0)\otimes Z_2(0)
 +b\bigl(Y_1\otimes Z_2(0)+Z_1(0)\otimes Y_2\bigr)
 +d\,Y_1\otimes Y_2\\
&\quad=\alpha\,Z_1(0)\otimes Z_2(0)
 +\beta\,Z_1(1)\otimes Z_2(1)
 +\gamma\,Y_1\otimes Y_2,
\end{aligned}
\]

where

\[
\alpha=a+\frac{2+\omega}{3}b,\qquad
\beta=-\frac{2+\omega}{3}b,\qquad
\gamma=b+d-\omega b.
\]

When one selected block is a singleton and the other costs \(c\) product terms, this replaces a representation costing \(2c+2\) terms by one costing at most \(2c+1\). The pair-plus-single case gives **6 → 5**; triple-plus-single gives **8 → 7**. The formula can be multiplied by any fixed outside tensor word.

The pinned Encabulator solved the three formal basis systems needed to determine this identity, using 756 metered rational operations. A separate generator emitted [SingletonFiberRewrite.lean](audit/fiber_rewrite/SingletonFiberRewrite.lean), which proves its denominator-cleared form for arbitrary integer parameters and preservation under an arbitrary outside Eisenstein amplitude. The [formal receipt](audit/fiber_rewrite/receipt.json) records the compile and exact derivation.

Applying that same rule in every eligible conditional piece of the selected witnesses removes 1, 1, 1, 13, and 106 terms at sizes 11, 12, 13, 16, and 19 respectively. The five exported witnesses contain every coefficient and atom word. Their denominators are 81, 243, 243, 729, and 2,187.

### Independent verification of the full witnesses

The independent checker did not accept a small projected residual as proof of the complete witness. For sizes 11, 12, and 13, it evaluated every distinct physical amplitude pattern. Because each single-site atom has equal first and second coordinates, the \(2^m\) patterns selecting coordinate 0 or coordinate 2 cover all \(3^m\) physical basis amplitudes.

For all five witnesses, including sizes 16 and 19, it also subtracted the literal previous full witness and checked every changed outside-word piece in its complete local A/B tensor basis. The numbers of independently checked changed pieces were 1, 1, 1, 13, and 106. This verifies the actual exported coefficients without expanding a nineteen-site tensor into billions of entries. Five deliberately corrupted coefficients failed those checks. See [the audit program](audit/audit_fiber_witnesses.py) and [its receipt](audit/fiber_witnesses/receipt.json).

## 3. Mathematical reuse worked through two generations

The first reuse step extracted smaller phase-dependent blocks from previously certified full witnesses. The useful new small blocks included costs 6 at size 4, 25 at size 7, and 35 at size 8. All three phase choices of these blocks passed independent physical-amplitude verification and Lean checking. Their sources and proofs are in [the primitive catalogue](block_search/inherited_block_results.json) and [the primitive audit](audit/inherited_blocks/receipt.json).

The second step used the newly improved full witnesses as inputs. Removing a nonzero pure-B term yields a new block. Applying the exact local substitution \(A\mapsto A\), \(B\mapsto\omega^rB\) then generates the required phases. Every occurrence of a B atom contributes a coefficient phase; shifting P labels alone would be incorrect.

| Source witness | New block cost | Coefficient of \(B^{\otimes m}\) in the phase-zero block |
|---:|---:|---|
| 11 copies, 138 terms | 137 | \(6+4\omega\) |
| 13 copies, 322 terms | 321 | \(6+4\omega\) |
| 16 copies, 1,198 terms | 1,197 | \(-9-10\omega\) |
| 19 copies, 4,684 terms | 4,683 | \(9+19\omega\) |

Size 12 is absent from this table because the global phase-rotation argument does not generate all three target phases when the copy count is divisible by three. The full size-12 witness remains valid.

An independent review reproduced all twelve phase-map hashes, checked the nonzero removed coefficients, verified the B-letter phase factors, and inverted the substitutions to recover the source coefficients. See [the second-generation catalogue](block_search/second_generation_catalogue.json) and [independent inheritance review](phase_search/second_generation_review.json).

### Fixed-domain removal comparisons

Each composition variant used the same **12,622 proposal tuples**: up to 32 triples, 4 pairs, 6 singletons, and at most one extra block from the declared list, with total size at most 100. Costs and available certified identities changed; the proposal domain did not.

Restoring each second-generation block to its first-generation cost while keeping all other inputs fixed gave:

| Improved primitive removed | Tensor bounds through size 1,000 that became worse |
|---:|---:|
| Size 11 | 0 |
| Size 13 | 141 |
| Size 16 | 314 |
| Size 19 | 1 |

The second generation improves 456 bounds beyond the first generation plus the local rewrite. This demonstrates useful mathematical reuse in this construction catalogue. The size-11 capability is valid but redundant in the tested domain.

The variant labelled “second generation without direct fiber rewrite” still contains primitives descended from earlier rewritten witnesses. It removes the direct application of the rewrite from the composition template; it does not remove all historical use of that identity. The [independent composition audit](audit/composition_audit.json) and [comparison data](block_search/second_generation_composition_results.json) preserve that distinction.

## 4. Larger finite bounds and the unchanged exponent

Selected bounds resulting from the compact constructions and their tensor closure are:

| Copies | Previous bound | Final bound | Construction |
|---:|---:|---:|---|
| 14 | 556 | 552 | 11-copy witness tensor 3-copy witness |
| 22 | 19,160 | 18,736 | 19-copy witness tensor 3-copy witness |
| 25 | 73,656 | 72,406 | Inherited size-4 block |
| 26 | 103,716 | 102,744 | Inherited size-8 block |
| 28 | 265,052 | 264,080 | Inherited size-10 block |
| 29 | 379,872 | 378,414 | Inherited size-8 block |
| 30 | 652,000 | 646,392 | 19-copy witness tensor 11-copy witness |
| 31 | 930,563 | 926,710 | Second-generation size-13 block |
| 32 | 1,466,521 | 1,435,096 | Second-generation size-16 block and local rewrite |
| 34 | 3,408,296 | 3,396,286 | Second-generation size-13 block |
| 35 | 5,664,250 | 5,611,324 | Second-generation size-19 block and local rewrite |
| 37 | 12,778,472 | 12,639,838 | Second-generation size-16 block |

The larger constructions are represented by compact exact recipes rather than millions of separately printed terms. The package contains 17 compact generators used by the final envelope, their primitive dependencies, and the formal Boolean coefficient checks. See [compact construction certificates](block_search/compact_construction_certificates.json).

The twenty-one-copy construction remains the best asymptotic generator in the tested catalogue:

\[
\chi(N^{\otimes21})\le10,552,
\qquad
\alpha=\frac{\log_3(10,552)}{21}
\approx0.4015485973468767.
\]

The uniform constructive bound remains

\[
\chi(N^{\otimes m})\le7,671\cdot10,552^{\lfloor m/21\rfloor}.
\]

Exact rational residue potentials certify the final finite catalogue's eventual tensor behavior: a sufficient threshold is size 122, after which adding 21 copies multiplies its best available bound by 10,552. The audit checked all 2,100 potential inequalities, the compact generators, and all reported compositions through size 1,000. This is optimality within the specified finite generating set. It gives no lower bound on the actual stabilizer rank and does not rule out a better construction outside the catalogue.

## 5. Searches that did not improve the bounds

The expanded phase searches considered both signs of every rank-two projective direction, mixed small blocks, selected rank-three codes, and inherited blocks.

| Search domain | Parameter evaluations |
|---|---:|
| Signed rank two, pure triples | 1,379,021 |
| Signed rank two with optional pair and singleton | 5,209,380 |
| Rank three, 190 five-column patterns | 7,503,100 |
| Signed rank two with one inherited primitive | 43,023,000 |
| **Total** | **57,114,501** |

These are parameter evaluations in structured formula searches. Removing repeated labelled block-column multisets and repeated unused-column parameterizations leaves 54,451,833 distinct labelled multisets. Linear changes of basis and other symmetries were not fully quotiented, so this is not a count of mathematically inequivalent problems.

No generic term-count bound from these domains improves the prior finite envelope or asymptotic exponent. All 165 saved per-copy minima were independently recomputed with arbitrary-precision integer character sums and 48,924 distinct coefficient queries. Six small pair-containing minima were expanded, atom words merged, and every A/B coordinate checked. Two merged counts improved, 54 → 27 and 162 → 81, but remained above the previous bounds of 10 and 36 at those sizes.

The native engine certified rational Fourier ranks 9 and 27 and every relevant shift action using 38,861 metered operations. The exact commutation residuals were zero. A deliberately incorrect Gaussian multiplication action produced nonzero residuals in the same checks. An integer-safety bound also reduced one size-23 macro domain from 24 to 23 triples; the excluded case was not silently evaluated with overflowing arithmetic.

Separate local searches rejected all 1,105 lower-cost supports in the specified two-triple macro dictionary for the earlier conditional target. A final size-33 check examined 75 normalized macro targets and 22,179 exact support systems, with no improvement. These are restricted support exclusions. Larger pair and macro constructions were not exhaustively simplified for every possible atom cancellation. Full domains and limitations are in [the phase README](phase_search/README.md), [its campaign summary](phase_search/campaign_summary.json), and [the block README](block_search/README.md).

## 6. RACR implementation and controlled experiment

The implemented prototype applies the RACR paper's residual checks, cost-aware routing, bounded refinement, operational memory, and recovery rules to native exact-algebra work. Its performance question is whether routing makes a fixed set of support-feasibility checks cheaper. The mathematical search and reuse results above were evaluated separately.

Each task asks whether a target lies in the span of a supplied product-atom support. Calibration used 90 systems. Evaluation used **180 distinct systems**, with site counts 3, 4, or 5 and support sizes 3, 5, or 7. The support-family split quotients site permutations and a common phase rotation. Target categories include the Norrell target, constructed span members, omitted-row perturbations, and cat states. Rank-loss examples deliberately defeat a naive modular rejection rule.

Six policies received identical candidates and action implementations:

1. Full exact elimination.
2. Fixed modular screening followed by exact fallback.
3. Fixed projection with bounded refinement and exact fallback.
4. A frozen greedy selector using calibration costs.
5. RACR using the same initial costs plus residual history and adaptive route estimates.
6. RACR with cross-task memory reset for every candidate.

The same acceptance checker enforces a complete-system certificate for every result. Positive answers satisfy every equation. Negative exact answers carry a checked left-annihilator. Modular rejections require full coefficient column rank and increased augmented rank, independently recomputed by a different algorithm. All projected attempts, residual calculations, fallbacks, and final exact checks share one operation budget. Exhaustion produces an unresolved result.

RACR temporarily stops proposing projected solves in a feature bucket after repeated full-residual failures. Two certified full solves permit a fresh projected trial. That permission is an operational heuristic; the next trial still needs its own complete residual audit. The prototype does not establish a universal re-lock theorem or implement every possible RACR branch-planning and value-estimation component.

The [protocol](controller/PROTOCOL.md), [implementation description](controller/IMPLEMENTATION.md), [source](controller/benchmark.py), corpora, seeds, and thresholds were hashed in [the freeze record](controller/freeze.json) before calibration and evaluation. Three deterministic permutations were run sequentially after the mathematical workers stopped, rotating policy execution order. No policy was tuned after seeing the held-out results.

### Performance results

Every policy certified the same **47 feasible and 133 infeasible systems**, with no unresolved tasks. Three permutations and six policies produced 3,240 held-out task executions. An independent offline audit replayed every emitted certificate and all 126 budget-curve points. It additionally strengthened 118 modular certificates with exact rational rank checks. See [the replay audit](audit/controller_certificate_replay.json).

| Policy | Median evaluation CPU | Median CPU including calibration |
|---|---:|---:|
| Full exact | 0.541 s | 0.541 s |
| Fixed modular → exact | **0.262 s** | **0.262 s** |
| Fixed projected → exact | 0.462 s | 0.462 s |
| Calibrated greedy | 0.256 s | 0.838 s |
| RACR prototype | 0.282 s | 0.864 s |
| RACR without memory | 0.253 s | 0.835 s |

Calibration cost 0.582 CPU seconds and is charged to all calibrated policies in the cold-start column. End-to-end evaluation timing includes matrix reconstruction, observing features, route choice, screening, failed attempts, residual checks, final certificate checking, memory updates, and certificate logging. Offline corpus construction and aggregate report production are experiment setup/analysis.

The three paired RACR/fixed-modular CPU ratios were **0.9426, 0.9659, and 1.1709**. RACR was about 5.7% and 3.4% faster in the first two permutations and 17.1% slower in the third. The aggregate evidence supports **no consistent routing advantage** over the strong fixed baseline. These are short, subsecond runs on a narrow workload, so small timing differences deserve little weight.

The no-memory and greedy policies choose the same frozen modular route on every evaluation task; their timing differences reflect execution overhead and measurement variation. This ablation supplies no evidence that memory improves the workload. RACR did choose alternative routes, but incurred 237,770–296,742 native rational operations per pass, compared with 231,213 for fixed modular and 657,971 for full exact. Modular operation counts are recorded separately and are not directly interchangeable with rational-operation counts.

![Frozen controller results, including calibration and all repetitions](figures/racr-controller-results.png)

The shared-budget curves are conservative prefixes of measured sequential runs. The task that crosses a budget is charged as nonpreemptible overshoot and earns no completed-before-budget credit. They are not hard real-time cancellation experiments. Raw per-task certificates, route changes, timings, all repetitions, and the full result tables are retained under [controller](controller/evaluation_results.json).

## 7. What the formal checks establish

The new Lean artifacts cover:

- Every phase of the size-4, size-7, and size-8 primitive amplitude identities.
- The general denominator-cleared singleton-assisted macro identity and its multiplication by an outside Eisenstein amplitude.
- A native projection-lifting gate, a false projected-match counterexample, and an exact inconsistency certificate.

The projection example gives identical observed constraints for two different full targets. The correct target admits a row-lifting certificate; the false target has a nonzero omitted-coordinate residual and a left-annihilator obstruction. Its source is [ProjectionGate.lean](audit/projection_gate/ProjectionGate.lean), generated by [projection_gate.py](audit/projection_gate.py).

These are checked arithmetic and amplitude theorems. The new five full-witness files also have complete exact computational audits. Integration of the new results into the upstream stabilizer-rank library remains outstanding: that checkout and its original Lean dependencies were unavailable. The package therefore makes no claim that a new upstream `stabrank` theorem was compiled in this run. Negative-control files and their expected failures are preserved and clearly separated from successful compile receipts.

## 8. Roles, source links, and reproducibility

The Encabulator operations used here contain no language-model call. They are mathematical programs for exact elimination, span construction, recurrence work, and certificate production. AI assistance supplied research direction, selected search representations, and wrote the adapters and reporting code. Exact search found and checked coefficients inside those declared spaces; independent arithmetic and Lean checked the resulting statements.

The relevant pinned upstream files are:

- [Exact algebra and discovery machinery](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/f8169b150b069919f16097961994059162c61d1e/companions/discovery/discover.py).
- [Native recurrence theorem machinery](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/f8169b150b069919f16097961994059162c61d1e/companions/theorems/src/lib.rs).
- [Programmatic Lean emitter used by the previous recurrence campaign](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/f8169b150b069919f16097961994059162c61d1e/research/theorems/formalize.py).

This round's added Lean emitters are [audit_inherited_blocks.py](audit/audit_inherited_blocks.py), [emit_fiber_rewrite.py](audit/emit_fiber_rewrite.py), and [projection_gate.py](audit/projection_gate.py). They generate Lean text from exact data and fixed proof constructions. The upstream emitter and these new adapters have separate provenance; the new adapter source is included in this package.

The ZIP contains both supplied inputs, all new source code, explicit witnesses, compact recipes, Lean files, logs, negative controls, frozen benchmark data, every recorded controller certificate, and a one-command isolated verification runner. The external Encabulator checkout and compiler installations are specified by revision/version and hashes rather than duplicated. No paid model API is needed to replay the computations.

See [README.md](README.md) for reproduction. [MANIFEST.json](MANIFEST.json) and [SHA256SUMS](SHA256SUMS) cover the final package. Verification runs in a temporary copy so the recorded experiment remains intact.

The assembled package passed all nine verification stages after relocation into that temporary copy, including the Lean compiles, full witnesses, inherited phase maps, controller certificates, and final catalogue audit. The [packaged replay receipt](replay_logs/summary.json) and complete logs are included.

## 9. Interpretation and next research targets

The strongest result is the reusable exact identity and its demonstrated descendants. A small certified rewrite improved five existing full witnesses; four of those witnesses became new primitives; three of the improved primitive sizes materially strengthened later constructions under removal tests. This is concrete capability reuse within a bounded algebraic family.

The routing experiment supplies a useful counterweight: exact gates and adaptive state can be implemented without allowing projected false positives, but this workload gives no robust reason to prefer the adaptive controller over modular screening followed by exact fallback. A larger controller study would need costlier native tasks, additional genuinely complementary actions, disjoint structural families, and enough repetitions to distinguish overhead from benefit. Its hypotheses should be frozen before examining those outcomes.

For the mathematics, the next meaningful target is a construction whose per-copy growth improves on the twenty-one-copy generator. Further repetitions of the same bounded phase domains are unlikely to resolve that target. The current record directs attention toward new block dictionaries, broader cancellation rules, or genuinely different construction families, with every reduction carrying an explicit lift to the full identity.
