# Baseline · Chris Hunt's Norrell construction

Start with Chris Hunt's 8 December 2026 preprint, [*An explicit product stabilizer-rank family for the qutrit Norrell state giving γ_N < 0.401549, formalized in Lean 4*](https://doi.org/10.5281/zenodo.24994447).
The [original package](../round%201/inputs/norrell-product-stabilizer-rank-v1/README.md)
already lives inside Round 1. Its 15 files match Hunt's supplied v1 archive byte for byte.
The [pinned copy](https://github.com/HMarcusWH/norrell-stabilizer-rank/tree/2e9950d86b0934a5fe04c27e5f5174c1060870cc/round%201/inputs/norrell-product-stabilizer-rank-v1)
preserves the paper, witnesses, code, attribution and verification receipts.

## Get the starting materials

For an independent attempt, use Hunt's release directly or have the organizer
send only the exported directory. Both campaign reports are public.

From the repository root in a full Git checkout with original line endings,
run these commands with Python 3.11 or later and Git. Pick a new destination directory.

```sh
python -m benchmark.archive check
python -m benchmark.archive export ../hunt-v1
cd ../hunt-v1
python verify/verify_norrell_product_family.py
```

The export repeats the integrity check and copies only Hunt's files. It contains
neither campaign's results. The check compares both campaign trees against the
published snapshot, checks the Git index, and verifies the checkout against
the original manifests. Extra files inside either round also fail the check.
Use a disposable checkout for campaign replays because they can write logs and
receipts. Round 2's historical `--include-baseline` option replays Round 1.

The last command checks Hunt's construction using exact arithmetic. The optional
external five-copy witness check and the Lean 4.29.1 rebuild have separate
[instructions](../round%201/inputs/norrell-product-stabilizer-rank-v1/README.md#quick-reproduction).

## What to compare

Hunt's 21-copy construction uses 10,552 product terms. Its exponent upper bound
is $\log_3(10552)/21$. For an independently verified construction using $r$
terms on $m$ copies, the strict improvement test is $r^{21} < 10552^m$.
Use integer powers. A smaller finite construction can still leave this exponent
bound unchanged. Round 1 also uses tensor products of smaller blocks for its
finite comparisons.

## Provenance

| Supplied artifact | SHA-256 |
|---|---|
| Original v1 ZIP | `5afc0bed063d1d50c4f1280ce9b1f34bea39a848bec185bc6b0ce197831d52be` |
| [Paper](../round%201/inputs/norrell-product-stabilizer-rank-v1/norrell-product-stabilizer-rank-2026.pdf) | `3bebad1c6bbf6a2a95a77f656c3a90a5bd0e3e5b10940fb71a8363c2e6297136` |
| [Manifest for the other 14 files](../round%201/inputs/norrell-product-stabilizer-rank-v1/SHA256SUMS.txt) | `52d72d03fa5e2b01a7ee201716c5b25e52f7dc168e99df5b97195cfa86123365` |

Use the manifest to verify an exported directory. The ZIP hash identifies the
original container and can change when files are repacked.

Hunt's release specifies CC BY 4.0 for the PDF, prose and figures, and MIT
for Lean and Python code and witness JSON. Credit Chris Hunt and cite
[10.5281/zenodo.24994447](https://doi.org/10.5281/zenodo.24994447) for this baseline.
