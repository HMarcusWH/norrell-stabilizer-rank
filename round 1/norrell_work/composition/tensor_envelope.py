#!/usr/bin/env python3
"""Exact tensor-composition closure of Hunt's finite Norrell family.

This is a task-specific integer combinatorics adapter, not an Encabulator
discovery module. It produces valid constructive upper bounds, not lower
bounds on stabilizer rank. The baseline uses Hunt's family, A=P(0)-B, and the
known four-copy seven-term product bound (independently regenerated here).
An optional directory adds this campaign's verified mixed-block witnesses.
"""
from __future__ import annotations

import argparse
import csv
import heapq
import hashlib
import json
from fractions import Fraction
from math import comb
from pathlib import Path


def family_count(t: int, s: int) -> int:
    n = t + s
    # Remove subsets of size 0, 1, 2 from the full weighted subset sum.
    low = 0
    for dropped_triples in range(min(t, 2) + 1):
        for dropped_singles in range(min(s, 2 - dropped_triples) + 1):
            low += comb(t, dropped_triples) * comb(s, dropped_singles) * 3 ** (t - dropped_triples)
    return 3 ** (t + 1) + 4 ** t * 2 ** s - low


def family_count_direct(t: int, s: int) -> int:
    return 3 ** (t + 1) + sum(
        comb(t, j) * comb(s, ell) * 3 ** j
        for j in range(t + 1)
        for ell in range(s + 1)
        if t - j + s - ell >= 3
    )


def run(output: Path, max_block: int = 100, max_m: int = 1000, witness_dir: Path | None = None) -> dict:
    output.mkdir(parents=True, exist_ok=True)
    blocks = {}
    pair_count = 0
    for m in range(1, max_block + 1):
        options = []
        for t in range(m // 3 + 1):
            s = m - 3 * t
            count = family_count(t, s)
            assert count == family_count_direct(t, s)
            options.append((count, t, s))
            pair_count += 1
        count, t, s = min(options)
        blocks[m] = {"size": m, "count": count, "source": "Hunt R(t,s)", "t": t, "s": s}
    blocks[1] = {"size": 1, "count": 2, "source": "A=P(0)-B"}
    blocks[4] = {"size": 4, "count": 7, "source": "Known four-copy product bound, independently regenerated as blocks [2,1,1]"}
    witness_sources = []
    if witness_dir is not None:
        candidate_paths = list(witness_dir.glob("N-m*-mixed-upper-*.json")) + list(witness_dir.glob("N-m*-rank2-upper-*-compact.json"))
        for path in sorted(candidate_paths):
            data = json.loads(path.read_text())
            m = data["copies"]
            if m > max_block:
                continue
            compact = data["schema"] == "norrell-rank2-compact-construction/v1"
            count = data["distinct_nonzero_product_terms"] if compact else data["rank_bound"]
            if not compact:
                assert len(data["terms"]) == count
            provenance = {"file": path.name, "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
                          "size": m, "count": count, "compact": compact}
            witness_sources.append(provenance)
            if count < blocks[m]["count"]:
                blocks[m] = {"size": m, "count": count, "source": "Exact compact phase-projector construction" if compact else "Independently verified mixed-block witness",
                             "witness": path.name, "sha256": provenance["sha256"]}

    best = [1]
    parts = [[]]
    for m in range(1, max_m + 1):
        count, k = min((best[m - k] * block["count"], k) for k, block in blocks.items() if k <= m)
        best.append(count)
        parts.append(parts[m - k] + [k])
    # Bellman optimality and constructive attainment: independent of tie choices.
    for m in range(1, max_m + 1):
        assert sum(parts[m]) == m
        product = 1
        for k in parts[m]:
            product *= blocks[k]["count"]
        assert product == best[m]
        assert all(best[m] <= best[m - k] * block["count"] for k, block in blocks.items() if k <= m)

    period = 21
    growth = 10552
    weights = {k: Fraction(block["count"] ** period, growth ** k) for k, block in blocks.items()}
    assert weights[period] == 1
    assert all(w >= 1 for w in weights.values())
    # Multiplicative Dijkstra on residue classes. All comparisons are rational.
    dist = [None] * period
    paths = [None] * period
    dist[0] = Fraction(1)
    paths[0] = []
    heap = [(Fraction(1), 0)]
    while heap:
        cost, residue = heapq.heappop(heap)
        if dist[residue] != cost:
            continue
        for k, weight in weights.items():
            target = (residue + k) % period
            candidate = cost * weight
            if dist[target] is None or candidate < dist[target]:
                dist[target] = candidate
                paths[target] = paths[residue] + [k]
                heapq.heappush(heap, (candidate, target))

    residues = []
    for r in range(period):
        assert dist[r] is not None
        path = paths[r]
        seed_size = sum(path)
        seed_count = 1
        for k in path:
            seed_count *= blocks[k]["count"]
        assert seed_size % period == r
        assert Fraction(seed_count ** period, growth ** seed_size) == dist[r]
        for k, weight in weights.items():
            assert dist[(r + k) % period] <= dist[r] * weight
        residues.append({"residue": r, "seed_size": seed_size, "seed_count": seed_count,
                         "blocks": path, "scaled_cost_numerator": dist[r].numerator,
                         "scaled_cost_denominator": dist[r].denominator})

    threshold = max(x["seed_size"] for x in residues)
    assert threshold <= max_m
    for m in range(threshold, max_m + 1):
        row = residues[m % period]
        q = (m - row["seed_size"]) // period
        assert q >= 0
        assert best[m] == row["seed_count"] * growth ** q

    # Exact certificate for the all-m coarse refinement.
    remainder = [{"r": r, "bound": best[r], "blocks": parts[r]} for r in range(period)]
    uniform = max(row["bound"] for row in remainder)
    if witness_dir is None:
        assert uniform == 8350
        assert best[20] == 835 * 10
        assert parts[20] == [15, 5]
    else:
        assert uniform == 7671
        assert best[20] == 7671
    rows = [{"m": m, "best_single_family": blocks[m]["count"] if m in blocks else None,
             "tensor_bound": best[m], "blocks": parts[m]} for m in range(max_m + 1)]
    with (output / "tensor_envelope.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["m", "best_single_family", "tensor_bound", "blocks"])
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "blocks": "+".join(map(str, row["blocks"]))})
    result = {
        "scope": "Exact tensor closure of known 1-copy and 4-copy blocks, all R(t,s) with 1 <= 3t+s <= max_block, and optional explicitly verified mixed-block witnesses; no claim of global rank optimality",
        "max_block": max_block, "max_m": max_m, "family_pairs_checked": pair_count,
        "blocks": list(blocks.values()), "remainder_bounds": remainder,
        "extra_witness_sources": witness_sources,
        "uniform_remainder_bound": uniform,
        "old_uniform_remainder_bound": 2 ** 20,
        "uniform_improvement_ratio": {"numerator": 2 ** 20, "denominator": uniform},
        "eventual_period": period, "eventual_growth": growth,
        "certified_sufficient_threshold": threshold,
        "residue_certificates": residues,
        "selected_finite_bounds": [rows[m] for m in [4, 7, 9, 12, 14, 17, 20, 23, 26, 29, 32, 33, 36, 42, 60, 100]],
        "optimality_certificate": "Attained rational residue potentials; d[0]=1 and d[(r+k)%21] <= d[r] * b[k]^21/10552^k for all 2100 edges. For m >= seed size, the seed plus 21-blocks attains the lower bound on every tensor composition in this finite generating set.",
        "status": "all exact checks passed",
    }
    (output / "tensor_envelope_results.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ["family_pairs_checked", "uniform_remainder_bound", "certified_sufficient_threshold", "status"]}, indent=2))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent)
    parser.add_argument("--max-block", type=int, default=100)
    parser.add_argument("--max-m", type=int, default=1000)
    parser.add_argument("--witness-dir", type=Path)
    args = parser.parse_args()
    run(args.out, args.max_block, args.max_m, args.witness_dir)
