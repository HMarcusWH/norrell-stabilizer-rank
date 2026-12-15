# Run a cross-architecture comparison

**Status: open protocol.** No participating team, budget, competitive result or live seed has been recorded. The [historical references](../results/) remain fixed. Teams can enter any subset of the five tracks.

## What counts as evidence?

| Track | Question | Primary evidence |
|---|---|---|
| A · Reproduction | Can another implementation recover the result? | Exact witness and scope of independent reconstruction. State which inputs or code came from a prior campaign. |
| B · Discovery | Can the method lower a finite bound or Hunt's exponent? | Verified distinct product terms at a given copy count. Compare against both historical rounds and the optimized starting bound. |
| C · Efficiency | What does a certified answer cost? | Coverage at matched budgets, then cold and warm time, CPU and peak memory on the same tasks. |
| D · Refereeing | Which defects does an independent checker detect? | True and false accepts and rejects, plus abstentions, on blinded valid and corrupted witnesses. |
| E · Transfer | Does an exchanged technique help on unseen supports? | Paired before/after coverage and cost on the same withheld tasks, with and without the exchanged technique. |

Use separate tables per track. A discovery may be expensive, and successful replay may require little search. A mathematical upper bound does not establish a minimum. A feasibility rejection concerns a single candidate support. A time limit always means unresolved.

## 1. Agree on terms and pin them

An organizer and both teams complete a copy of the [terms template](terms-template.md) outside the checkout. Choose the active tracks, sizes, search budget, hardware, pairing, authorship, cutoff and disclosure schedule **before** generating any live tasks. Pin both solver revisions or executable digests and record access to published results. The archived 180 cases are public regression tests. Use fresh cases for prospective claims.

For a baseline-only attempt, share the [Hunt export](../baseline/) directly. A team that has already read the reports can independently implement a method, but should disclose its exposure. Use a neutral custodian or separate operator if the organizer also competes.

## 2. Generate one private package

Use a clean checkout at the agreed commit, Python 3.11+ and a private directory outside the clone. The command creates a new directory. It never writes to the campaigns.

```sh
python -m benchmark.freeze ../agreed-terms.md --out ../private-run
```

Share **only** `terms.md`, `freeze.json` and the printed digest initially. The record commits to the terms, Git revision, Python version, seed, two disjoint 180-task inputs, 16 referee cases and answer key. The answer key uses a seed-keyed commitment. Hold back the whole private folder. Use a new seed for each experiment. The script generates a random 32-byte seed by default. Its hash commits to a choice but cannot establish when it was made. Publish the digest in a dated record before releasing any input.

1. For C release `tasks/competition.json`. For D release `challenge.json` with no labels. Send the same bytes to all teams. The [support](workloads.md) and [referee](referee.md) guides specify the formats. Their separate generator commands are for standalone pilots.
2. Keep the transfer set, key and seed private. Each team returns a [submission digest](../submissions/) before anyone sees rivals' outputs. For D submit verdicts before scoring them. Disclosure of the reference checker is mandatory if it was used.
3. Lock the entries, then compare the evidence. Reproduce outputs, test counterexamples, record failures and exchange attributed techniques. A team may exchange a mathematical identity or a specification without sharing proprietary source.
4. For E pin the updated solver before releasing `tasks/transfer.json`. Run the original solver and the updated version on exactly these tasks with matched settings. Alternate order, reset state and isolate any change unrelated to the transfer. Record both positive and negative changes. This measures transfer within the support families tested here.
5. After closing all tracks, disclose the seed and answer key. Reproduce the package with the recorded Python version at the recorded Git commit, using a new destination. Compare all hashes with the original published commitments.

```sh
python -m benchmark.freeze ../private-run/terms.md --seed-file ../private-run/seed.bin --out ../replay
cmp ../private-run/freeze.json ../replay/freeze.json
```

## 3. Account for all costs

Use the same hardware for direct speed ratios. Report cross-device results separately. List software versions, precision, parallelism and memory limits. Measure complete wall time from input reading through matrix construction, transfers, execution, synchronization, host return, certificate checks and logging. Include failed attempts. Measure one-time setup, calibration and compilation separately, then add them for cold totals. Report peak resident host bytes and document device peaks separately. Retain all repetitions, budget overshoot and all unsupported cases. Match the baseline to the task, including optimized native alternatives when available.

Report verified coverage before speed. Compare times at equivalent work and output quality. Summarize paired differences, individual runs and dispersion. Identify timing as participant-reported unless another party repeated it under the agreed conditions. No speedup claim follows from the historical short runs.

## 4. Review and publish

Check submissions against the previously announced protocol digest and compare the manifest hash to the one locked at the deadline. The CLI checks arithmetic and file consistency. A participant can create its own freeze file, so a matching external commitment and independent review matter.

Record a separate evidence status for each claim in the review. **Submitted** means reported. **Reproduced** requires an independent rerun or reconstruction. **Verified** identifies the exact checker and scope. **Formalized** names the theorem, dependencies and successful proof check. **Refuted** requires a counterexample or failed necessary condition. **Inconclusive** covers exhausted budgets and insufficient evidence. Record any novelty assessment separately.

Publish a new [submission](../submissions/) only after agreed disclosure. Include the digest, checker revision, track-specific result, limitations, attribution and disputes in the review. Keep the [original citation](archive.md) stable.
