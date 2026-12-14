# Independent controller review

Reviewed before evaluation on 14 December 2026. The inspected benchmark source is
`d7de62d312911d0c4abffcdd700fd334be50a8f816fd279d5d6f5ffd5d4ae75d` (SHA256).
The paired machine-readable record is `controller_review.json`.

## Result

No remaining soundness blocker was found in the bounded support-feasibility
experiment. This is a source review and execution of the small controls. It is
not a proof of the complete Python program or a universal RACR result.

| Concern | Observed implementation |
|---|---|
| Exact acceptance | Every candidate point is checked on every full equation. A projected match cannot be accepted by itself. |
| Exact rejection | Reduced obstructions are lifted by zero-padding and checked as full left-annihilators. |
| Modular rejection | The coefficient rank must equal the number of columns and the augmented rank must be larger. A separately implemented incremental column-span checker recomputes both ranks. |
| Rank loss modulo the screening prime | Escalates to exact arithmetic. The control admits a rational solution whose denominator is the screening prime. |
| Resource cap | One Encabulator `Work` object survives all projected solves, residual checks, fallback, dual construction, and final rational audit within a task. |
| Budget exhaustion | Recorded as `UNRESOLVED`; it does not become an infeasibility certificate. |
| Information given to route selection | The declared `(site count, support size)` bucket, calibration route costs, and prior operational memory. Hidden generating coefficients, target category, and future truth labels do not enter `choose`. |
| Shared implementations | Every arm uses the same three routes and full checker; no arm-exclusive answer or factorization cache is present. |
| Calibration | Route costs come only from the calibration corpus. The complete declared support-family fingerprints are distinct across calibration and evaluation. |
| Timing | Per-task timing includes matrix reconstruction, observer, controller, all route attempts, final checking, memory update, and certificate serialization/write. Full-pass timing adds the loop and file close. Calibration cost is charged in the cold-start comparison. |
| CPU budgets | Conservative prefix curves are computed from measured sequential costs, with the crossing task charged and no completed-before-budget credit. They are not hard real-time cancellation runs. |

The modular full-column-rank requirement matters mathematically. An invertible
coefficient minor modulo the prime has a determinant invertible at that prime.
If an exact rational solution existed, the corresponding square subsystem would
give a solution that reduces modulo the prime. An augmented-rank increase is
therefore a contradiction. When the coefficient rank drops, that reasoning is
unavailable; modular inconsistency alone is insufficient.

## Corrections made before freezing

1. The phase-recovery control now computes and checks the full two-coordinate
   commutation residual, rather than returning a literal success flag.
2. The projection control now retains two of three equations in a two-unknown
   system, observes a nonzero omitted-equation residual, performs refinement,
   and obtains a verified obstruction. The previous tiny fixture selected all
   rows and did not exercise refinement.
3. The implementation and report distinguish permitting a fresh projected
   trial from proving that a reduced model has re-locked. Two certified full
   solves only permit a trial; that trial still requires its own full audit.

The final controls pass for projection/refinement, modular rank loss, budget
exhaustion, the noncommuting one-coordinate projection, restored two-coordinate
commutation, and the memory lock/retrial sequence.

## Limits relevant to interpretation

- The experiment measures checking a fixed candidate corpus. It does not
  measure mathematical discovery or guarantee that routing finds better
  constructions.
- The no-memory ablation resets its state before every task. Its chosen route
  therefore coincides with the frozen greedy selector; any time difference can
  include the extra controller bookkeeping.
- The family fingerprint quotients coordinate permutations and a common phase
  rotation. This is a declared family split under those transformations, not a
  split under every possible algebraic equivalence.
- The full identity residual and the update/projection commutation residual
  are distinct diagnostics. Neither a small projected residual nor two earlier
  certified anchors proves the next projected candidate.
- Modular operation counts and Encabulator rational operation counts measure
  different work; they should not be added as though they were identical units.
- Cold-start costs, all repetitions, unresolved tasks, and failed reduced
  attempts should remain visible even if one reported median is favorable.

Independent replay of emitted evaluation certificates can be added after the
timed runs, without changing the frozen source or policies.
