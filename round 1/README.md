# Norrell / Encabulator research campaign

This package contains the 14 December 2026 investigation of the supplied Chris Hunt Norrell product-stabilizer construction.

Start with **norrell-encabulator-report.md**. The principal constructive results are:

| Copies | Product-stabilizer upper bound |
|---:|---:|
| 7 | 26 |
| 12 | 231 |
| 17 | 2,046 |
| 20 | 7,671 |
| 23 | 27,838 |
| 33 | 2,383,468 |

These improve the specified finite-copy tensor baseline, not the best asymptotic exponent. Novelty in the wider literature is unestablished. The 21-copy bound of 10,552 and exponent below 0.401549 remain the supplied result.

## Contents

- **inputs/norrell-product-stabilizer-rank-v1/**: the supplied paper, original Lean source, verifier, original witnesses, and author-provided receipts, preserved with their original attribution.
- **norrell_work/phase_search/**: bounded construction searches, explicit mixed witnesses, compact phase-projector certificates, exact minima, and derivations.
- **norrell_work/sparse_search/**: independent Encabulator algebra checks, complete small-support enumeration, local-rewrite obstruction, and full-permutation-orbit obstruction.
- **norrell_work/audit/**: independent matrix models, actual native Encabulator recurrence runs, programmatic Lean emission, compiler receipts, coefficient nonvanishing, original-family optimality proof, and the new seven-copy amplitude certificate.
- **norrell_work/composition/**: exact tensor closure, improved all-copy remainder bound, residue certificates, and independent exhaustive-orbit verification.
- **source-dependencies.json**: pinned Encabulator revision, source paths, hashes, and direct links.
- **SHA256SUMS**: hashes of the packaged inputs, source, and evidence.

Each research subdirectory has a detailed Markdown explanation. The new adapters are identified separately from the pre-existing engine code.

## Runtime requirements

Python 3.10 or later is sufficient for the new scripts. NumPy and SymPy are needed for all Python checks. The recorded environment used Python 3.12.16, NumPy 2.3.5, and SymPy 1.14.0; requirements.txt pins the two packages.

Native recurrence replay additionally needs Rust. Lean replay used Lean 4.35.0, importing only its standard Init module. It needs no Mathlib download. These are new campaign certificates; the original supplied formalization targets Lean 4.29.1 and was not rebuilt here.

## Pinned Encabulator dependency

The engine checks require Riemann-Encabulator-2 commit:

    f8169b150b069919f16097961994059162c61d1e

Either set ENCABULATOR_ROOT to a checkout at that revision, or place its source at vendor/encabulator relative to this package. The three required engine files are listed with hashes and direct source URLs in source-dependencies.json. An exported source tree containing those paths is sufficient; Git metadata is unnecessary.

For a fresh full checkout:

    git clone --no-checkout https://github.com/HMarcusWH/Riemann-Encabulator-2.git vendor/encabulator
    git -C vendor/encabulator checkout f8169b150b069919f16097961994059162c61d1e

Set RUSTC and LEAN to compiler paths if they are not on PATH. The runners reject engine source files with mismatching hashes.

## Verify the supplied certificates

From the package root, with the dependency and runtimes available:

    python run_verification.py

This replays the original Python verifier, independently verifies the mixed witnesses through the Encabulator, verifies lossless physical-coordinate orbits, replays the compact phase certificates and analytic symmetry certificate, recomputes both tensor envelopes, runs the native recurrence audit, and regenerates/compiles the new Lean amplitude certificate. Logs and a summary are written under replay_logs.

For Python checks without the Rust/Lean compiler stages:

    python run_verification.py --python-only

The independent mixed-witness algebra step still requires the pinned Encabulator Python source.

The run regenerates receipts and therefore changes timing fields and hash manifests for those outputs. The packaged SHA256SUMS describes the delivered snapshot before replay.

## Repeat the searches

Certificate replay is sufficient to check the constructive bounds. To independently reproduce all configuration counts and the bounded negative-search findings, also run:

    python norrell_work/phase_search/code_phase_search.py
    python norrell_work/phase_search/mixed_phase_search.py
    python norrell_work/phase_search/mixed_pair_phase_search.py
    python norrell_work/phase_search/nested_blocks.py
    python norrell_work/phase_search/rank2_certificate.py
    python norrell_work/sparse_search/replay.py

The full sparse replay includes all 41,664 exact support solves and all 1,561 coordinate-fiber inventories. The rank-two domains and mixed-block multiplicity caps are specified in the phase-search README.

## Meaning of the certificates

The seven-copy Lean theorem covers every qutrit amplitude of its 26-term decomposition. It does not import the paper's rank or stabilizer predicates. The mathematical product-stabilizer upper bound combines that identity with the original atom facts. The larger witnesses have exact structural and/or exhaustive-orbit certificates, not new Lean rank theorems.

The source report preserves these distinctions, the search limits, and attribution to the supplied paper. No publication or external review is implied by the package.
