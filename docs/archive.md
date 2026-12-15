# Citing and preserving the original campaigns

The citation target is the **14 December 2026 publication**. It includes the original README, Round 1, Round 2, inputs, logs and receipts. These links will keep resolving to that version as the benchmark evolves.

- Marcus Hermansson (2026), [Norrell stabilizer-rank research: two Encabulator campaigns](https://github.com/HMarcusWH/norrell-stabilizer-rank/tree/2e9950d86b0934a5fe04c27e5f5174c1060870cc), commit `2e9950d86b0934a5fe04c27e5f5174c1060870cc`. [Round 1 report](https://github.com/HMarcusWH/norrell-stabilizer-rank/blob/2e9950d86b0934a5fe04c27e5f5174c1060870cc/round%201/norrell-encabulator-report.md) · [Round 2 report](https://github.com/HMarcusWH/norrell-stabilizer-rank/blob/2e9950d86b0934a5fe04c27e5f5174c1060870cc/round%202/norrell-racr-encabulator-report.md) · [Download snapshot](https://github.com/HMarcusWH/norrell-stabilizer-rank/archive/2e9950d86b0934a5fe04c27e5f5174c1060870cc.zip)
- Chris Hunt (2026), [An explicit product stabilizer-rank family for the qutrit Norrell state giving γ_N < 0.401549, formalized in Lean 4](https://doi.org/10.5281/zenodo.24994447). Preserve the author attribution, CC BY 4.0 for the supplied paper, prose and figures, and MIT for the supplied code and witnesses as described in the [original release](../round%201/inputs/norrell-product-stabilizer-rank-v1/README.md). Those terms do not automatically apply to other contributions.

[Machine-readable citation](../CITATION.cff) targets the historical campaigns. For a new result include the participant, method revision, benchmark commit, workload and submission SHA-256, named checker and scope of verification. Attribute borrowed techniques to their sources. Never give a participant credit for a result it has not submitted.

## Archive policy

Keep both paths, including spaces, exactly as published. Put corrections, additional receipts, independent runs and commentary outside those directories. Do not repack the ZIP consumed by Round 2. Its input hash is part of the frozen protocol. Use a full clone with Git line-ending conversion disabled for checks.

| Directory | Files | Published Git tree |
|---|---:|---|
| `round 1/` | 99 | `63fde2a790bc26e31521e46d84050dbecd4842c1` |
| `round 2/` | 147 | `d303f6920ec723b570fff411f5005e8590cae8bf` |

The Git tree IDs bind names, modes and file contents. Run `python -m benchmark.archive check` before and after new work. Run legacy campaign scripts only in a disposable copy. The Round 1 runner regenerates receipts in place. The Round 2 option `--include-baseline` refers to its bundled Round 1 campaign. See [baseline](../baseline/) for Hunt alone.

## Release notes for maintainers

If publishing an archival release, use **Original Encabulator Norrell Research — Rounds 1 & 2** with tag `v1.0.0` targeting publication commit `2e9950d86b0934a5fe04c27e5f5174c1060870cc`. Verify the peeled tag against this exact SHA before publication. Keep the benchmark on its own version line. The publication commit is already citable without a tag.
