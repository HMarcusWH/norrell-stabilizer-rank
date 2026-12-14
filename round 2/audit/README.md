# Independent audit of the RACR–Encabulator campaign

## Result

The audit passed the original campaign replay, all five new explicit full
witnesses, the final finite catalogue calculation, and every emitted controller
certificate. Five positive Lean files compile with Lean 4.35.0. Their theorems
cover exact amplitude arithmetic, projection lifting, and the reusable macro
rewrite; they do not introduce a stabilizer-rank predicate.

| Audit | Evidence |
|---|---|
| Prior archive | All 98 manifest entries match; all nine original replay stages pass. See `baseline_input_integrity.json` and `baseline_replay/replay_logs/summary.json`. |
| Projection gate | Actual Encabulator reduced/full solves and row-lifting coefficients; valid re-lock and a projected-zero/full-false example compile in Lean. See `projection_gate/receipt.json`. |
| New primitive identities | Sizes 4, 7, and 8, with costs 6, 25, and 35, at all three phases. Independent physical-coordinate checking and Lean cover all amplitudes. See `inherited_blocks/receipt.json`. |
| New full witnesses | Five literal exported witnesses independently match the old exact construction. See `fiber_witnesses/receipt.json`. |
| Reusable fiber rule | Generic denominator-cleared coefficient identity for arbitrary integer parameters, plus multiplication by any outside Eisenstein amplitude. See `fiber_rewrite/receipt.json`. |
| Controller | Source review, controls, all 3,240 emitted certificates, all route/memory transitions, and all 126 budget-curve points pass. See `controller_review.md` and `controller_certificate_replay.json`. |
| Final composition | Six fixed-domain variants, four second-generation removal ablations, 17 compact generators, all 1,000 positive-size tensor bounds, and 2,100 exact residue inequalities pass. See `composition_audit.json`. |

The Encabulator dependency is pinned to commit
`f8169b150b069919f16097961994059162c61d1e`. The used `discover.py` has SHA256
`163c05ac8d31b93261c0d9a2c884bd989cb9e1061d59d590e65302efd8429399`.
The formal generators check that source digest before importing the engine.

## The projection gate is a real full-equation check

Let `P1=A+omega B` and `P2=A+omega^2 B`, with
`omega^2+omega+1=0`. On the two-column support
`{P1⊗P1, P2⊗P2}`, write the coefficients as
`u+p omega` and `v+q omega`. Retaining only the `AA` and `AB` coordinates
gives four rational equations. Both targets `3(A²−B²)` and `3(A²+B²)` have
the same projection and the same exact reduced solution:

`(u,v,p,q)=(1,2,-1,1)`.

The first target has zero full residual. The second has residual `−6` in the
real `BB` equation. An exact left-annihilator also rejects the second full
system. The omitted equations are linear combinations of the retained rows,
but their right sides must satisfy those same combinations. The generated
Lean theorem checks that condition; projected agreement alone is insufficient.

`projection_gate.py` calls Encabulator `ObservationFactor` for the reduced
solve, both full solves, and every row-lifting coefficient. A separate exact
dot-product replay checks the returned data before the program emits Lean.
The entire fixture and its certificate construction use 1,165 native metered
operations. This is a gate example, not a speed benchmark.

Three controls reject a corrupt row lift, the false full target with a perfect
projection, and an intentionally false Lean identity. The file
`projection_gate/CorruptProjectionGate.lean` is **supposed to fail compilation**;
its expected failure is recorded in `negative_lean_compile.log`.

## New full witnesses: what was checked independently

| Copies | Prior explicit terms | New explicit terms | Changed outside-word fibers | Complete local A/B coordinates checked |
|---:|---:|---:|---:|---:|
| 11 | 139 | 138 | 1 | 4 |
| 12 | 231 | 230 | 1 | 8 |
| 13 | 323 | 322 | 1 | 16 |
| 16 | 1,211 | 1,198 | 13 | 208 |
| 19 | 4,790 | 4,684 | 106 | 1,696 |

The verifier reads the candidate files and subtracts the literal prior
denominator-cleared witness. It groups changed terms by their identical
outside atom word and verifies that the complete remaining local tensor is
zero in every group. Consequently the entire emitted difference is zero,
including for the two larger witnesses. This check does not rely on a
derivation label in their JSON files.

For 11, 12, and 13 copies it additionally evaluates every physical Boolean
amplitude using independent integer arithmetic. These respectively cover all
`3^11`, `3^12`, and `3^13` qutrit basis amplitudes, because every atom has the
same coordinate-zero and coordinate-one amplitudes. The two larger witnesses
use the exact delta-fiber proof against the replayed prior construction.
Every exported witness has the claimed number of distinct nonzero terms.
Five deliberately perturbed coefficients fail the local audit.

## The reusable rule is kernel-checked

For two macro sites put `Z0=X+Y` and `Z1=X+omega Y`. For arbitrary integer
parameters `a,b,d`, the new Lean theorem proves, after multiplying by 3,

\[
a Z_0\otimes Z_0+b(Z_0\otimes Y+Y\otimes Z_0)+dY\otimes Y
=\alpha Z_0\otimes Z_0+\beta Z_1\otimes Z_1+\gamma Y\otimes Y,
\]

where

\[
\alpha=a+\frac{2+\omega}{3}b,\qquad
\beta=-\frac{2+\omega}{3}b,\qquad
\gamma=(1-\omega)b+d.
\]

Encabulator solves the three parameter-basis systems exactly, using 756
metered operations. `emit_fiber_rewrite.py` builds the coefficient definitions
from those solutions, emits a proof for arbitrary integer parameters, and
proves that multiplication by any outside amplitude preserves the equality.
This gives a reusable formal statement rather than only testing the numerical
parameters encountered in the five witnesses.

The inherited primitive certificates separately verify all three phase
versions of the size-4, size-7, and size-8 blocks in physical coordinates.
They exhaust 1,200 Boolean patterns in total and instantiate the resulting
theorems for every `Fin (3^n)` qutrit basis index. Nine corrupted-coefficient
controls fail. Their construction does not call the searcher's arithmetic
helpers.

These are task-specific programmatic emitters around the Encabulator's exact
output. They are separate from the repository's existing Lean emitters. Lean
checks the generated source. No model is called by these programs while they
solve systems, emit Lean, or verify it.

The positive files contain no `sorry`, `native_decide`, `sorryAx`, or custom
rank axioms. The generic linear-arithmetic proofs use the ordinary Lean
axioms `propext` and `Quot.sound`; concrete finite identities are proved by
kernel reduction. No upstream `stabrank` project with its genuine definitions
was available to this run, so these results are reported as amplitude and
coefficient identities rather than a fully formalized product-stabilizer-rank
theorem.

## Final catalogue and asymptotic scope

The independent count implementation uses closed elementary-symmetric counts,
not the searcher's recurrence. It reproduces all minima from the six
12,622-proposal variants and all four second-generation removal experiments.
It also verifies the Boolean coefficient identity for each of the 17 compact
generators used in the final tensor compositions.

The final envelope improves the prior bound at 659 sizes among `1..1000`.
The second inheritance pass improves 456 sizes relative to the first pass,
although the number of sizes improved over the prior campaign remains 659.
Removing the second-generation primitive improvement at sizes 11, 13, 16, and
19 changes respectively 0, 141, 314, and 1 of those tensor bounds.

All 21 residue seeds are achievable by their listed block paths. Their exact
rational potentials satisfy all 2,100 generator-edge inequalities. These two
facts prove the eventual formula within this finite catalogue: for `m>=122`,
use the seed in residue `m mod 21` and pad by 21-copy blocks of cost 10,552.
The exact tensor optimum therefore has period 21 and multiplicative growth
10,552 beyond that safe threshold. The uniform remainder bound is 7,671.
A deliberately changed potential fails the audit.

This catalogue calculation does not prove a lower bound for product-stabilizer
rank. It establishes an optimum over the recorded constructive generators.
The exponent `log_3(10552)/21` is unchanged. Additional atom cancellation or
other constructions could improve the true rank upper bounds further.

The second-generation arm with no *direct* fiber rewrite still uses
fiber-derived primitive identities. It is not a counterfactual removal of all
knowledge obtained from the fiber rule.

## Controller outcome and independent replay

The independent replay rebuilds every task's rationalified native matrix
without importing the benchmark solver or checker. It checks all 3,240
emitted records, comprising 846 point certificates, 1,026 left-annihilators,
and 1,368 modular certificates. There are 376 distinct exact task/certificate
pairs; repeats are matched to already replayed canonical certificate bytes.
For all 118 distinct modular certificates, the offline verifier additionally
computes exact rational augmented ranks.

All six policies on all three permutations agree on 47 feasible and 133
infeasible tasks. All policy route and memory transitions, per-task native
caps, cold-start charges, and 126 CPU-budget curve points reproduce. No task
in this recorded evaluation is unresolved; the separate exhaustion control
does return `UNRESOLVED` as required.

Median CPU times are approximately 0.282 seconds for RACR, 0.262 seconds for
the efficient fixed modular route, and 0.541 seconds for full exact solving.
The three paired RACR/modular ratios are 0.9426, 0.9659, and 1.1709. These
small timings do not establish a consistent RACR speed advantage over the
efficient fixed comparator. Calibration costs another 0.582 seconds and is
included in the reported cold-start comparisons. This is fixed-corpus
feasibility throughput, not a measure of mathematical discovery.

## Reproduce the audit

Use the pinned Encabulator source, Lean 4.35.0, and the prior campaign package.
The audit scripts themselves use only the Python standard library. The prior
campaign's own replay retains its documented dependencies.

```bash
export ENCABULATOR_ROOT=/path/to/pinned/encabulator
export NORRELL_BASELINE=/path/to/prior/campaign
export LEAN=/path/to/lean-4.35.0/bin/lean

python audit/projection_gate.py
python audit/audit_inherited_blocks.py
python audit/emit_fiber_rewrite.py
python audit/audit_fiber_witnesses.py
python audit/audit_controller_certificates.py
python audit/audit_compositions.py
```

Run the controller certificate replay only after the benchmark trace files
exist. The source review is historical evidence for the frozen benchmark
hash, so it is not regenerated from a different source revision. The original
nine-stage replay was run in the isolated `baseline_replay` copy; the original
input package and the pinned Encabulator checkout were not edited.
