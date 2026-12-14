# What this controller experiment measures

This is a bounded RACR-inspired routing prototype around the actual Encabulator exact solver. It is not a full implementation or validation of every claim in the RACR paper. The task is to decide whether a supplied target belongs to the span of a supplied product-atom support. The candidate supports are fixed before comparison: this experiment measures feasibility checking and verification throughput, not the generation of new mathematical ideas.

## Native systems

At a site, `P[k] = A + omega^k B` and `B = B`, with `omega^2 + omega + 1 = 0`. A support is a set of products of these four atoms over 3, 4, or 5 sites. The matrix is constructed in the independent `(A,B)` tensor basis and rationalified into two coordinates for each Eisenstein coefficient. A complex entry `a+b omega` acts on coefficient coordinates by the rational matrix `[[a,-b],[b,a-b]]`.

There are nine feature buckets: site count in `{3,4,5}` and support size in `{3,5,7}`. Calibration uses ten tasks per bucket; evaluation uses twenty. Every generated support has a different fingerprint across both corpora. The fingerprint canonically quotients coordinate permutations and a common phase rotation of all `P` labels. This is a declared support-family split under those transformations, not a claim to hold out every possible algebraic equivalence or a new problem domain. Policies only see the bucket and the current matrix/target, not the evaluator's target-generation category or hidden construction coefficients.

The four target categories are constructed span members, the Norrell target `A^m`, targets perturbed in the last tensor coordinate, and cat targets `A^m+lambda B^m`. A perturbation is not assumed to be infeasible: its exact outcome is established by the solver and checker. Every tenth support in each bucket is scaled by the screening prime 1009 to exercise modular rank loss. Nonzero column scaling preserves rational span but can destroy modular rank.

## Actions and exact gates

The full route uses `ObservationFactor` from the pinned Encabulator. A successful solution is independently substituted into all equations. An obstruction is a transported left-annihilator, checked against every column and the right side.

The modular route uses forward row elimination modulo 1009. It can reject only if the coefficient matrix has full column rank and the augmented rank is larger. An independent column-span implementation recomputes both ranks. A rank-deficient modular image always escalates, because loss of coefficient rank can otherwise produce a false rejection.

The projected route initially uses the first `max(2, number_of_unknowns/2)` rational equations. Every candidate point is checked on all equations; the first violated omitted equations are then added. There are at most three refinements before a full solve. A reduced-system left-annihilator is lifted by zero-padding and checked on the full system. A single Encabulator `Work` object meters every attempt, residual calculation, fallback, and final exact certificate audit for the task.

The full identity residual and the update/projection commutation residual have different meanings. Controls compute both a failing one-coordinate phase projection and a restored two-coordinate projection. The companion native projection-gate artifact supplies a stronger, Lean-checked example of lifting reduced constraints only when omitted constraints are compatible.

## Policies and memory

The fixed arms use full, modular-first, or projected-first actions. Greedy selects the route with the smallest calibration mean route CPU within each feature bucket.

RACR starts from the same calibration costs and updates the observed route cost with an exponential moving average (new observation weight 1/4). After two consecutive projected tasks with failed full residuals in a bucket, it temporarily removes that route. Two subsequently certified full solves permit a fresh projected trial. That operational recovery rule does **not** prove that the next reduced model is valid: the next trial must pass its own complete audit. It is a bounded heuristic for allocating attempts, not a universal re-lock theorem. The no-memory ablation resets the cross-task state for every candidate. It can therefore coincide with the calibrated greedy arm; a tie is an informative outcome.

There is no policy-exclusive factorization or result cache. This prototype does not implement a separate autonomous branch planner, learned value model, or global optimal controller. The live mathematical work uses certified block inheritance and records its own removal comparisons separately.

## Timing and limits

Three permutations are used. Policy execution order is rotated and arms run sequentially after the mathematical search workers finish. Per-task timing includes matrix reconstruction, observing the declared features, route choice, screening, all exact attempts, residuals, certificate verification, memory updates, and certificate JSON serialization/write. The full-pass timer includes the surrounding loop and file close. Aggregate report generation and offline corpus construction are experiment setup/analysis, not policy workload. Calibration fitting and all calibration solves are charged separately and added to the cold-start cost of every calibrated arm.

CPU and wall times are both retained. Each task has a shared cap of 2,000,000 native rational operations and 4096 normalized rational bits. A cap produces `UNRESOLVED`, not `INFEASIBLE`. Modular operations are separately counted field-arithmetic estimates; they are not interchangeable with native rational operations. Process memory is not isolated per arm, and no policy memory-saving claim is made.

The matched CPU-budget curves are replayed from the measured sequential task costs, not separate real-time cancellation runs. Fixed loop overhead is allocated evenly so the complete-pass CPU cost is charged. The task that crosses a budget is reported as nonpreemptible overshoot and earns no completed-before-budget credit. This gives a conservative prefix comparison, not a hard real-time deadline guarantee.

The corpus, protocol, implementation, seeds, thresholds, and CPU budgets are hashed in `freeze.json` before calibration and evaluation. Changes after freezing abort the run. All repetitions and per-candidate certificates are retained, including negative outcomes.
