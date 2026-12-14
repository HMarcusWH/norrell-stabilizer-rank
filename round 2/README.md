# Norrell × RACR × Riemann Encabulator — 14 December 2026

Start with [the report](norrell-racr-encabulator-report.md), or [the TL;DR](TLDR.md).

This package contains the completed second campaign: five improved explicit witnesses, reusable primitives, larger compact constructions, exact and Lean audits, bounded unsuccessful searches, and a frozen comparison of six routing policies. The improved finite bounds are verified. The asymptotic exponent is unchanged, and the controller pilot does not show a consistent RACR advantage over the efficient fixed modular baseline.

## Contents

| Location | Contents |
|---|---|
| `inputs/racr-paper.pdf` | The supplied RACR paper, byte-identical to the attachment |
| `inputs/previous-campaign.zip` | The complete supplied first campaign, including the original Norrell material |
| `block_search/` | Exact rewrite, five full witnesses, inherited blocks, two composition generations, compact certificates, final bound table, negative macro searches |
| `phase_search/` | Four bounded phase searches, all saved minima, exact small witnesses, independent count and inheritance checks |
| `controller/` | Frozen protocol, implementation, calibration/evaluation inputs, source, all timings, and every emitted evaluation certificate |
| `audit/` | Independent arithmetic audits, five successful Lean files, expected-failure controls, source review, controller replay, and residue audit |
| `audit/baseline_replay_logs/` | Results of all nine prior-campaign verification stages |
| `figures/` | Controller comparison in PNG and SVG |
| `SOURCE_DEPENDENCIES.json` | Pinned engine revision, source hashes, input hashes, observed versions |
| `MANIFEST.json`, `SHA256SUMS` | Final file integrity manifest |

Large constructions are supplied as exact compact recipes. The five new full witnesses are fully expanded. The final CSV lists the optimal tensor compositions **within the recorded finite catalogue** through size 1,000; it does not assert optimal physical stabilizer rank.

## Reproduce the verification

The recorded environment was Python 3.12.16 and Lean 4.35.0. Python package versions are pinned in `requirements.txt`; NumPy supports the search/count adapters, SymPy supports independent exact checks where used, and Matplotlib is only needed to regenerate figures.

Use the [Encabulator repository](https://github.com/HMarcusWH/Riemann-Encabulator-2) at commit:

```text
f8169b150b069919f16097961994059162c61d1e
```

The external repository and compiler binaries are not embedded in this research archive. No model API, API key, or network access is needed once those dependencies are present.

From the extracted package directory:

```bash
python -m pip install -r requirements.txt
python run_verification.py \
  --encabulator-root /absolute/path/to/Riemann-Encabulator-2 \
  --lean /absolute/path/to/lean
```

The runner checks the package manifest and pinned engine source hashes, extracts the included previous archive, copies the campaign to a temporary directory, and runs nine verification stages. It checks the projection gate and its false-shortcut control; compiles the three inherited primitive Lean files; compiles the general rewrite theorem; verifies all five full witnesses; audits every saved phase minimum and six exact small witnesses; rechecks second-generation inheritance; independently replays all controller certificates and accounting; and recomputes the composition envelope and residue inequalities.

Original recorded data remain unchanged. New verification logs and receipts go into `replay_logs/`. An expected failure from the deliberately corrupted Lean projection file is handled by its generator and counts as a successful negative control. Do not expect every `.lean` file in the archive to compile successfully: the corrupt file is intentionally false.

For fresh performance measurements using the already frozen source and corpora:

```bash
python run_verification.py \
  --encabulator-root /absolute/path/to/Riemann-Encabulator-2 \
  --lean /absolute/path/to/lean \
  --benchmark
```

This reruns calibration and all six policies over three evaluation permutations in the isolated copy. It preserves the original measurements. Timing values and adaptive route choices may vary with the machine and measurement noise; the exact certified outcomes must agree.

To also rerun the previous archive's nine original stages, add `--include-baseline`. This optional path additionally requires a Rust compiler. Rust 1.94.0 was used for the recorded baseline replay:

```bash
python run_verification.py \
  --encabulator-root /absolute/path/to/Riemann-Encabulator-2 \
  --lean /absolute/path/to/lean \
  --rustc /absolute/path/to/rustc \
  --include-baseline
```

The included [baseline summary](audit/baseline_replay_logs/summary.json) already records a successful original replay. Raw search reproduction commands are documented in the phase and block READMEs. The default verifier checks the recorded certificates and sufficient exact conditions; it does not repeat every enumeration in the search campaign.

## Scope and attribution

The Encabulator is invoked as deterministic mathematical software. AI assistance designed the campaign and adapters. The exact solver and algebraic programs generated/checked coefficients; programmatic emitters wrote Lean source; Lean and separate exact checkers validated the resulting identities.

The new Lean results are amplitude, coefficient, and projection-lifting theorems. New upstream `stabrank` integration is outstanding. The routing study is a native support-feasibility microbenchmark: its 180 distinct evaluation systems were reused across six policies and three permutations, producing 3,240 certified outcomes. It does not measure autonomous mathematical discovery or validate the complete RACR framework.

The source repository was not edited or published by this campaign. All new code needed for the delivered research is included here.
