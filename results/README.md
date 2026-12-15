# Norrell reference results

These are historical comparisons derived from the [frozen campaigns](https://github.com/HMarcusWH/norrell-stabilizer-rank/tree/2e9950d86b0934a5fe04c27e5f5174c1060870cc). [Reference records](references.json) point to the source catalogues, tables, reports and receipts. New participants use [submissions](../submissions/).

[Selected rows](reference.csv) show upper bounds for products of single-qutrit stabilizers. At 12 copies, four different comparisons matter.

| Column | Terms | How to read it |
| --- | ---: | --- |
| [hunt_family](../round%201/inputs/norrell-product-stabilizer-rank-v1/README.md) | 256 | Minimize Hunt’s formula R(t,s) over 3t + s = 12. |
| [baseline](../round%201/norrell_work/composition/baseline/tensor_envelope.csv) | 252 | Combine the known four-copy block with an eight-copy block, giving 7 × 36. |
| [round1](../round%201/norrell_work/composition/extended/tensor_envelope.csv) | 231 | Add the first campaign’s constructions and recompute tensor combinations. |
| [round2](../round%202/block_search/tensor_envelope_final.csv) | 230 | Use the final catalogue after the second inheritance pass. |
| strict_target | 199 | The largest term count that would improve Hunt’s exponent at 12 copies. This is a target, with no witness claimed. |

The tensor baseline uses Hunt’s blocks of sizes 1–100 plus known one-copy and four-copy bounds of 2 and 7. The raw formula alone gives 3 and 8 there. For larger sizes the raw formula column still evaluates Hunt’s expression directly. The three tensor columns combine blocks of size at most 100. A single improved block can strengthen many rows.

## Compare a result

Run from the repository root with Python 3.11 or later.

```sh
python -m benchmark.scoring check
python -m benchmark.scoring score 12 230
python -m benchmark.scoring table
```

The check recomputes all four archived tensor tables, including the intermediate Round 2 table. It validates each partition and every comparison through 1,000 copies. The table command writes all 1,000 rows as CSV to standard output. The score command compares positive integer counts. For large values use arbitrary-precision integers when reading JSON or CSV.

A tie earns no improvement. A construction using r terms for m copies improves Hunt’s exponent exactly when **r²¹ < 10552ᵐ**. At 11 copies the cutoff is 128. At 21 copies it is 10,551. Scoring only compares the supplied numbers. A mathematical result requires independent verification of the full construction.
