# Exact support feasibility

Each task asks whether a **given** set of product atoms spans a target. A rejection applies only to that support. This track measures certified throughput. Discovery of smaller decompositions is scored separately.

## Check the public reference run

From the repository root, with Python 3.11 or later, run

```sh
python -m benchmark.workloads replay
```

This independently checks the [Round 2 evaluation](../round%202/controller/evaluation.json) and all 18 traces without executing archive code. Each of the six policies, in each of three permutations, must certify the same 47 feasible and 133 infeasible cases. The result covers 3,240 certificates. Timings and controller decisions are outside this check.

## Prepare a blind comparison

The organizer keeps the seed and both generated files outside the checkout. Use a new private seed file containing at least 32 cryptographically random bytes. Run this command once per experiment, with an existing private parent and a new output directory.

```sh
python -m benchmark.workloads generate --seed-file /private/seed.bin --out /private/corpora
```

1. Before accepting runs, publish the generator commit, Python version and `manifest.json`. This commits to the seed bytes and exact competition and transfer files by SHA-256. Withhold the seed itself.
2. Give both teams only `competition.json`. Agree on the same hardware, limits and timing protocol. Keep each submitted JSONL, including unresolved cases. Check it against the organizer's copy of that exact corpus.
3. After the first comparison and exchange of methods, release `transfer.json`. Run both the frozen original and updated solvers on it under matched budgets.
4. After all runs, release the seed bytes and regenerate to a new directory with the same Python version and arguments. Compare hashes against the original manifest.

Each cohort contains 20 tasks per bucket by default, spanning all nine combinations of 3, 4 or 5 sites and 3, 5 or 7 atoms. The optional `--per-bucket` takes 1–100. Use multiples of 20 for balanced runs. The generator samples span members, last-coordinate perturbations, Norrell targets and cat targets, with periodic scaling by 1009 assigned in shuffled order to test modular rank loss. The files omit hidden coefficients and generation categories. Some categories can be inferred from target structure. A perturbation need not be infeasible.

All generated supports are disjoint across the two cohorts and the published calibration and evaluation sets **up to site permutations and a common phase rotation**. Other algebraic equivalences may remain. This is a within-domain transfer test.

## Data contract

Each corpus is a JSON array. A task provides the site count `m`, number of columns `k`, `support` (one word per column), `column_scale`, `target` and `id`. The ID is the lowercase SHA-256 digest of the task without the ID, encoded as UTF-8 JSON with sorted keys, decimal integers, no whitespace and no final newline.

At each site, symbols 0, 1, 2 mean $A+\omega^j B$ for that symbol $j$. Symbol 3 means $B$. Use $\omega^2+\omega+1=0$. Expand the product in lexicographic order, with $A$ before $B$ and the last site varying fastest. Multiply every column by `column_scale` (1 or 1009). Each target entry `[a,b]` means $a+b\omega$.

For each tensor coordinate with column entries $a_j+b_j\omega$, append two rows to the rational matrix $M$, first $[a,-b]$ and then $[b,a-b]$. Flatten the target pairs in order to form $t$. There are $2^{m+1}$ rows and $2k$ columns. The unknowns are the first rational coordinates of all coefficients followed by their second coordinates.

Return one JSON object per line, in any order, with exactly three fields. Replace `TASK_ID` with the supplied ID. Examples show the shape of the answers.

```jsonl
{"id":"TASK_ID","disposition":"FEASIBLE","certificate":{"kind":"point","point":["1/1009","0","0","0","0","0"]}}
{"id":"TASK_ID","disposition":"INFEASIBLE","certificate":{"kind":"modular","prime":1009,"rank":6,"augmented_rank":7}}
{"id":"TASK_ID","disposition":"UNRESOLVED","certificate":null}
```

| Certificate | Required evidence |
|---|---|
| `point` | `point` is a vector of length $2k$ satisfying $Mx=t$ exactly. |
| `left` | For `INFEASIBLE`, supply `{"kind":"left","left":[...]}` with one entry per row. The checker requires $yM=0$ and $yt\ne0$. |
| `modular` | The checker recomputes full column rank $2k$ and augmented rank $2k+1$ modulo 1009. Together they prove inconsistency over the rationals. A coefficient rank drop requires a different certificate. |
| `null` | Only for `UNRESOLVED`. A timeout or budget stop earns no certified answer. |

Use rational strings such as `"-1"` and `"2/3"`, with at most 1,234 decimal digits in each numerator and positive denominator. Missing, extra, duplicate or corrupted records invalidate the run.

```sh
python -m benchmark.workloads verify /private/corpora/competition.json answers.jsonl
```

Successful verification reports counts by disposition. Check the corpus hash against the published manifest independently. A passing run can include unresolved cases. Report certified coverage alongside costs.
