# Norrell stabilizer-rank research: two Encabulator campaigns

This repository preserves two completed AI-assisted research campaigns from **14 December 2026** on product-stabilizer decompositions of the qutrit Norrell state. It contains the supplied mathematical material, searches, exact witnesses, generated Lean certificates, independent audits, and reproduction instructions.

The starting point is **Chris Hunt’s supplied paper**, *An explicit product stabilizer-rank family for the qutrit Norrell state giving γₙ < 0.401549, formalized in Lean 4*. That work provides the 21-copy construction with 10,552 terms and the exponent bound

$$
\gamma_N^{\mathrm{prod}}\le\frac{\log_3(10,552)}{21}
\approx0.4015485973468767.
$$

Both campaigns retain that best asymptotic upper-bound exponent. Their contributions are improved finite constructions, exact structural results, and reproducible computational evidence. Priority against the wider literature has not been established, and the new term counts are constructive upper bounds rather than proven minimum ranks.

## Start here

| Material | Entry point |
|---|---|
| Original paper, verifier, Lean source, and author-provided receipts | [Supplied release](round%201/inputs/norrell-product-stabilizer-rank-v1/README.md) |
| Round 1: baseline reproduction, mixed blocks, phase projectors, restrictions | [Report](round%201/norrell-encabulator-report.md) · [README](round%201/README.md) |
| Round 2: reusable rewrite, inherited constructions, RACR experiment | [TL;DR](round%202/TLDR.md) · [Report](round%202/norrell-racr-encabulator-report.md) · [README](round%202/README.md) |
| Final finite bounds and explicit tensor compositions | [Envelope through 1,000 copies](round%202/block_search/tensor_envelope_final.csv) |
| Independent verification and formal scope | [Round-2 audit](round%202/audit/README.md) |

## What changed in each round

**Round 1** reproduced the supplied construction and improved six finite-copy bounds relative to its specified optimized tensor baseline:

| Copies | Baseline | Round 1 |
|---:|---:|---:|
| 7 | 28 | **26** |
| 12 | 252 | **231** |
| 17 | 2,224 | **2,046** |
| 20 | 8,350 | **7,671** |
| 23 | 28,810 | **27,838** |
| 33 | 2,405,635 | **2,383,468** |

It also tightened the uniform remainder factor to 7,671, proved recurrence and nonvanishing properties of the original family, and established exclusions within explicitly restricted local and symmetric search spaces.

**Round 2** used the supplied RACR framework to organize further exact work. A singleton-assisted local identity improved five full witnesses:

| Copies | Previous campaign | Round 2 |
|---:|---:|---:|
| 11 | 139 | **138** |
| 12 | 231 | **230** |
| 13 | 323 | **322** |
| 16 | 1,211 | **1,198** |
| 19 | 4,790 | **4,684** |

New witnesses became reusable primitives. Two generations of inheritance and tensor composition improved **59 previous bounds through 100 copies** and **659 through 1,000**. These are derived consequences of a finite construction catalogue. Seventeen compact generators support the final envelope; large constructions need not print millions of terms. Expanded phase searches evaluated 57.1 million parameter configurations without improving their generic count bounds beyond the stated baseline.

## What the RACR experiment showed

The controlled experiment measured support-feasibility checking, separately from the mathematical discoveries. Six policies processed 180 held-out systems over three permutations. All 3,240 emitted certificates were independently replayed and agreed on 47 feasible and 133 infeasible systems.

Median evaluation CPU was **0.282 seconds for RACR** and **0.262 seconds for fixed modular screening plus exact fallback**. RACR was faster in two permutations and slower in the third; calibration added 0.582 seconds. These short runs establish no consistent advantage over the efficient fixed baseline. The [frozen protocol, traces, and results](round%202/controller/IMPLEMENTATION.md) preserve failures, overhead, and the distinction between operational recovery and a proven valid projection.

## Software roles and proof scope

The invoked Encabulator operations are mathematical programs with **no LLM call inside them**. AI assistance supplied research choices and wrote task-specific adapters. Exact algorithms generated coefficients and certificates; programmatic emitters wrote Lean source; independent arithmetic and Lean checked the results.

The pinned engine supplies [exact algebra](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/f8169b150b069919f16097961994059162c61d1e/companions/discovery/discover.py) and an [existing recurrence-to-Lean emitter](https://github.com/HMarcusWH/Riemann-Encabulator-2/blob/f8169b150b069919f16097961994059162c61d1e/research/theorems/formalize.py). The [round-1 amplitude emitter](round%201/norrell_work/audit/emit_m7_certificate.py) and [round-2 rewrite emitter](round%202/audit/emit_fiber_rewrite.py) are separately identified campaign code.

The new Lean results prove amplitude, recurrence, coefficient, and projection identities. Full witnesses also have exact computational audits. Integration into the upstream stabilizer-rank library remains outstanding. The original paper’s Lean 4.29.1 project was preserved with its supplied receipts and was not rebuilt in these campaigns. New formal checks used Lean 4.35.0.

## Reproduce

Use the Encabulator revision `f8169b150b069919f16097961994059162c61d1e`. Recorded runtimes include Python 3.12.16, Lean 4.35.0, and Rust 1.94.0; Python dependencies are pinned in each round. From this repository’s root, quote paths containing spaces:

```bash
export ENCABULATOR_ROOT="/absolute/path/to/pinned/Riemann-Encabulator-2"
export LEAN="/absolute/path/to/lean-4.35.0/bin/lean"
export RUSTC="/absolute/path/to/rustc"
python -m pip install -r "round 2/requirements.txt"
python "round 2/run_verification.py" --include-baseline
```

This checks round 2 and its bundled round-1 archive in temporary copies, preserving the recorded experiments. Add `--benchmark` for fresh timings. Direct round-1 replay is `python "round 1/run_verification.py"`; that runner regenerates receipts in place, so use a working copy when preserving the delivered snapshot. Engine hashes and package manifests are checked where documented. Expected-failure Lean controls are intentional and handled by the runners. No model API or API key is needed to replay the computations.
