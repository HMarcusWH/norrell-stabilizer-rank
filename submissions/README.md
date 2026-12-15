# Submit a result

Prepare one **data-only** directory per result. You can keep a solver private. Describe its version, inputs, costs and dependencies well enough to interpret the evidence. Credit the source of each construction. Submit only material you can publish.

For a blind comparison, exchange the digest of each sealed entry by the agreed deadline. Keep the files private until all entries are locked. After disclosure, submit a pull request adding only `submissions/<team>-<run>/`. Use lowercase ASCII letters, numbers and hyphens. Preserve existing entries, including negative findings. Give corrections a new ID and link to the earlier entry.

For a blind Track D run, commit to the SHA-256 of `SHA256SUMS` **before** running the entry checker. It derives the reference verdicts to compute the confusion counts.

## Try a complete example

From a full clone with Python 3.11 or later, use a new temporary directory.

```sh
python -m benchmark.submission check benchmark/example
entry=$(mktemp -d)
cp -R benchmark/example/. "$entry/"
# Replace the example files with your data before sealing a real entry.
python -m benchmark.submission manifest "$entry" > "$entry/SHA256SUMS"
python -m benchmark.submission check "$entry"
```

The example is a public one-copy identity. It is excluded from participant results. The checker prints a SHA-256 digest of the manifest. Record that digest along with the JSON output. For a registered comparison use the organizer's previously published digest as an independent check.

```sh
python -m benchmark.submission check "$entry" --protocol-sha256 "$EXPECTED_DIGEST"
```

Without a path, `python -m benchmark.submission check` checks all published entries. It reports calculated results without assigning official status. The organizer must match each digest against the prior announcements and check the agreed conditions.

## Common files

| Path | Required contents |
|---|---|
| [submission.json](../benchmark/example/submission.json) | Follow the [metadata schema](../benchmark/submission.schema.json). Name your method and revision. Disclose exposure to the public results, reference code, other solvers and AI assistance. Choose one track. |
| `methodology.md` | Input sources, method, dependencies, authorship, license, limits, reproduction instructions and scope. Include supporting references for any formal or timing claims. |
| `negative-results.md` | Failed approaches, counterexamples and budget stops. Say explicitly if none occurred. |
| `capabilities.md` | Reusable technique, provenance, applicable inputs, limitations and what changed after exchange. State when nothing transferred. |
| `results.json` | Use the track-specific fields below. The checker recomputes the score. |
| `SHA256SUMS` | Generated last, covering all other files by relative path. Preserve the exact bytes and LF endings. |

For a pilot set `protocol` to `"pilot"`. For a registered comparison, set it to the lowercase SHA-256 of the public `freeze.json` and include byte-exact copies of **both** `freeze.json` and `terms.md`. See [organizer instructions](../docs/protocol.md). Use UTF-8, unique JSON keys, ordinary files and only the documented filenames. Do not include executable code, seeds, answer keys or unrelated files.

## Evidence per track

**A and B** — Submit [witnesses/product.json](../docs/witness.md) and a claim such as `{"copies":12,"terms":230}` in `results.json`. Submit distinct sizes separately. The verifier derives the count from the complete identity. A valid tie or loss stays in the record. Include the precise reproduction target for A, and the search domain, prior art, compute budget and elapsed cost for B. Compact proofs beyond the checker limits require separate review before they can be scored.

**C, D and E** — Copy the exact supplied input to `workload.json` and use `{"workload_sha256":"<64 lowercase hex characters>"}` in `results.json`. The digest covers the entire file including its line ending. The track determines which frozen hash is expected.

| Track | Original input | Additional evidence |
|---|---|---|
| C · Efficiency | `tasks/competition.json` | `performance.json` and `certificates/solver-1.jsonl`, `solver-2.jsonl`, etc. inside `certificates/` |
| D · Refereeing | `challenge.json` | `verdicts.json` in [verdict format](../docs/referee.md). Document rejection reasons in the methodology. |
| E · Transfer | `tasks/transfer.json` | `performance.json` and paired `certificates/before-1.jsonl`, `certificates/after-1.jsonl`, etc. Give both revisions and identify the transferred technique. |

Each [JSONL trace](../docs/workloads.md) must account for **every** task exactly once, including unresolved cases. Use matching consecutive file numbers from 1 through the number of repetitions.

## Performance record for C and E

This illustrative C record uses synthetic numbers. For E replace `solver` in each repetition with two objects named `before` and `after` with the same four fields. Retain all 3–30 preagreed repetitions. Use integer nanoseconds and bytes. Include accelerator details and host returns where applicable.

```json
{
  "hardware": "CPU, GPU, memory, threads and limits",
  "environment": "OS, compiler, runtime, precision and driver versions",
  "budget": "Agreed limits and treatment of overruns",
  "runs": [
    {"solver": {"setup_ns": 2000, "wall_ns": 12000, "cpu_ns": 11500, "peak_bytes": 4096}},
    {"solver": {"setup_ns": 1900, "wall_ns": 12400, "cpu_ns": 12000, "peak_bytes": 4096}},
    {"solver": {"setup_ns": 2200, "wall_ns": 12300, "cpu_ns": 11900, "peak_bytes": 4096}}
  ]
}
```

The checker verifies every certificate, reports coverage by repetition and summarizes self-reported time. For E it gives the signed change in resolved count for each pair. A fast run with many abstentions earns no automatic advantage. Timing, independence, novelty, attribution and experimental controls need human review.
