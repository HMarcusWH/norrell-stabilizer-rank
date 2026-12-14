# RACR–Encabulator round-two protocol

Frozen before evaluation: 14 December 2026.

## Separate questions

1. Can expanded, exactly certified Norrell constructions improve the existing finite or asymptotic upper bounds?
2. Does a residual-aware controller reduce the total cost of native exact-algebra work relative to efficient fixed and greedy alternatives?

A mathematical improvement alone does not establish a routing improvement. The controlled workload below measures verification/feasibility throughput and soundness; it does not measure autonomous mathematical discovery or broad RACR validity.

## Dependencies and baseline

The prior archive has SHA256 53ae0291e756a7dbd22790bd4aca323f165f019032ec1760018bca5c401ba4cf. The engine is pinned to f8169b150b069919f16097961994059162c61d1e. All final mathematical identities use exact arithmetic in Q(omega), omega^2+omega+1=0, or independent integer certificates.

The old six improved witnesses are regression fixtures, never held-out discoveries.

## Controlled native workload

Generate support-feasibility systems from products of P0, P1, P2, B in the (A,B) tensor basis at three, four, or five sites. Include:

- generic supports against the actual Norrell target;
- targets constructed in a support's span, with coefficients hidden from policies;
- omitted-row corruption cases and rank-deficient modular images;
- repeated feature classes but no repeated full support/target identity.

The complete rationalified matrix and target define the anchor state. Reduced states contain selected equations, their exact solution or obstruction, costs, and the first violated omitted equations.

Calibration and evaluation supports use disjoint seeds and complete support fingerprints. The evaluator writes both corpora and hashes before executing policy comparisons. No held-out truth labels enter training, route scores, or action selection.

## Routes and certificates

- Full: Encabulator exact elimination on all rows.
- Modular: a finite-field rank screen; an inconsistency is a valid rejection only when the coefficient matrix retains full column rank. All other cases escalate.
- Projected: exact elimination on a row subset; a left-annihilator can be lifted by zero-padding to certify full inconsistency. A candidate point must pass every full equation. Failed residuals refine the equation set and trigger exact fallback after a bounded number of refinements.

The common acceptance checker verifies Mx=b exactly or yM=0 and yb!=0 exactly. Modular rejections carry a full-column-rank augmented-rank certificate checked by an independent modular routine. A budget stop has disposition UNRESOLVED, never a mathematical rejection.

The full identity residual is distinct from the paper's update/projection commutation residual. A separate exact native phase-update test checks Pi A−Ared Pi, including a false projection shortcut and recovery by restoring both Eisenstein coordinates. No zero projected residual licenses a full identity.

## Policies

- Anchor: full exact elimination.
- Fixed modular: optimized modular screen followed by full exact elimination.
- Fixed projected: bounded equation-refinement route.
- Greedy: choose the lowest calibration mean CPU route within the declared (site count, support size) bucket.
- RACR: the same calibrated route costs, with a persistent residual-failure ledger, trust-region restrictions, bounded refinement, and certificate-gated recovery.
- RACR without memory: identical operation and certificate rules, but reset cross-task residual history.

All policies receive the same candidate set and action implementations. No result or factorization cache is exclusive to RACR. Each evaluation pass starts with empty operational memory and the same frozen calibration data.

## Accounting and comparisons

Record wall time, process CPU time, native rational operations, modular work, controller/observer/audit costs, route choices, exact solves, refinement steps, projection failures, certified outcomes, and unresolved tasks.

Every reported end-to-end time includes feature observation, matrix construction, route selection, modular screening, failed attempts, verification, and logging. Calibration cost is reported separately and also in a cold-start comparison. The policies may overlap in behavior; a tie or slowdown is a valid outcome.

Use three deterministic evaluation permutations and rotate policy execution order. Performance runs are sequential after the mathematical search workers finish, to reduce contention. Report paired totals and all repetitions, not only the best run. Do not infer universal speedup from this bounded workload.

Frozen resource cap per task: 2,000,000 Encabulator rational operations, 4,096 normalized rational bits, at most three projected refinements before full fallback. The full shared CPU budget is reported through cost-versus-certified-output curves, with identical budgets for each arm. Nonpreemptible final-task overshoot is reported; unresolved work does not count as rejected.

## Live mathematical search

Run omitted phase orientations, bounded higher-rank codes, new primitive identities, and coordinated block transformations. Record exact search domains and distinguish heuristic deferral from certified exclusion. New verified primitives may enter a later generation; preserve the parent certificate and perform removal/counterfactual comparisons on identical composition domains.

## Formal and reporting boundaries

Compile supported generated Lean identities. If upstream stabrank dependencies are unavailable, report the exact amplitude/lifting theorem scope rather than claiming a fully formalized rank theorem. Preserve all unsuccessful searches and verification failures. Publish a reproducible package with source, frozen protocol, traces, witnesses, independent checks, and measured limitations.
