#!/usr/bin/env python3
"""Independent, lossless orbit verification of explicit mixed-block witnesses.

This verifier imports neither the witness generator nor Hunt's verifier.
It checks the actual flat terms, validates every symmetry used to reduce the
state space, then exactly evaluates one representative of every orbit.
NumPy int64 is used only after an arbitrary-integer overflow bound passes.
"""
from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from collections import Counter
from pathlib import Path
import time

import numpy as np


ATOMS = [((0, 0), (0, 0), (-3, 0)),
         ((1, -1), (1, -1), (-2, -1)),
         ((2, 1), (2, 1), (-1, 1)),
         ((-1, 0), (-1, 0), (-1, 0))]


def verify(path: Path) -> dict:
    started = time.monotonic()
    raw = path.read_bytes()
    data = json.loads(raw)
    m = data["copies"]
    sizes = data["block_sizes"]
    assert sum(sizes) == m and set(sizes) <= {1, 2, 3}
    rows = [(tuple(coef), tuple(atoms)) for coef, atoms in data["terms"]]
    assert len(rows) == data["rank_bound"]
    assert all(len(a) == m and set(a) <= {0, 1, 2, 3} and c != (0, 0) for c, a in rows)
    table = {a: c for c, a in rows}
    assert len(table) == len(rows)
    denominator = data["denominator"]
    assert denominator > 0

    positions = {1: [], 2: [], 3: []}
    offset = 0
    for size in sizes:
        positions[size].append(tuple(range(offset, offset + size)))
        offset += size
    permutations = []
    # Each 2-block is symmetric. Each 3-block is symmetric in its first 2 sites.
    for size in [2, 3]:
        for block in positions[size]:
            perm = list(range(m))
            i, j = block[:2]
            perm[i], perm[j] = perm[j], perm[i]
            permutations.append(perm)
    # Adjacent transpositions generate permutations of identical whole blocks.
    for group in positions.values():
        for first, second in zip(group, group[1:]):
            perm = list(range(m))
            for i, j in zip(first, second):
                perm[i], perm[j] = perm[j], perm[i]
            permutations.append(perm)
    for perm in permutations:
        for atoms, coef in table.items():
            assert table.get(tuple(atoms[i] for i in perm)) == coef, "Flat witness lacks claimed symmetry"

    # Every atom takes the same amplitude at digit 0 and digit 1.
    assert all(atom[0] == atom[1] for atom in ATOMS)
    # The following patterns exhaust each block under the verified swaps.
    patterns = {1: [(0,), (2,)],
                2: [(0, 0), (0, 2), (2, 2)],
                3: [(a, b, c) for a, b in [(0, 0), (0, 2), (2, 2)] for c in [0, 2]]}
    choices = {size: list(itertools.combinations_with_replacement(range(len(patterns[size])), len(positions[size])))
               for size in [1, 2, 3]}

    # Each multiplication by an atom maps max(|a|,|b|) to at most 3 times
    # that value, using (a*c-b*d, a*d+b*(c-d)). The same bound controls each
    # intermediate product and the absolute sum of all terms.
    for atom in ATOMS:
        for a, b in atom:
            assert abs(a) + abs(b) <= 3
            assert abs(b) + abs(a - b) <= 3
    integer_bound = sum(max(abs(c[0]), abs(c[1])) for c, _ in rows) * 3 ** m
    assert integer_bound < 2 ** 63, "Use arbitrary-precision arithmetic for this witness"
    atom_ids = np.array([a for _, a in rows], dtype=np.int64)
    ca = np.array([c[0] for c, _ in rows], dtype=np.int64)
    cb = np.array([c[1] for c, _ in rows], dtype=np.int64)
    cache = {}
    for pos in range(m):
        for digit in [0, 2]:
            cache[pos, digit] = tuple(np.array([ATOMS[int(a)][digit][component] for a in atom_ids[:, pos]], dtype=np.int64)
                                      for component in [0, 1])

    def evaluate(x, perturb=False):
        a = ca.copy()
        b = cb.copy()
        if perturb:
            a[0] += 1
        for pos, digit in enumerate(x):
            c, d = cache[pos, digit]
            a, b = a * c - b * d, a * d + b * (c - d)
        return int(a.sum()), int(b.sum())

    representatives = 0
    for all_choices in itertools.product(*(choices[size] for size in [1, 2, 3])):
        x = [0] * m
        for size, chosen in zip([1, 2, 3], all_choices):
            for block, pattern_index in zip(positions[size], chosen):
                for pos, digit in zip(block, patterns[size][pattern_index]):
                    x[pos] = digit
        assert evaluate(x) == (denominator * (-2) ** x.count(2), 0)
        representatives += 1
    # Every local atom is nonzero at digit 2, so this corruption must be seen.
    x = [2] * m
    assert integer_bound + 3 ** m < 2 ** 63
    assert evaluate(x, perturb=True) != (denominator * (-2) ** m, 0)
    assert path.read_bytes() == raw, "Witness changed during verification"
    return {"file": path.name, "sha256": hashlib.sha256(raw).hexdigest(),
            "copies": m, "rank_bound": len(rows), "denominator": denominator,
            "symmetry_generators_checked": len(permutations),
            "distinct_binary_patterns_covered": 2 ** m,
            "qutrit_basis_states_covered": 3 ** m,
            "orbit_representatives_evaluated": representatives,
            "arbitrary_integer_overflow_bound": integer_bound,
            "negative_control_rejected": True,
            "status": "exact lossless verification passed",
            "seconds": time.monotonic() - started}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--witness-dir", type=Path, default=Path(__file__).resolve().parents[1] / "phase_search")
    parser.add_argument("--out", type=Path, default=Path(__file__).resolve().parent / "lossless_orbit_verification.json")
    args = parser.parse_args()
    receipts = []
    for m in [4, 7, 12, 17, 20]:
        paths = list(args.witness_dir.glob(f"N-m{m}-mixed-upper-*.json"))
        if not paths and m == 4:
            continue
        assert len(paths) == 1
        receipt = verify(paths[0])
        receipts.append(receipt)
        print(json.dumps(receipt), flush=True)
    args.out.write_text(json.dumps({"method": "Independent flat-witness symmetry verification plus exhaustive orbit evaluation; no sampling",
                                    "receipts": receipts}, indent=2) + "\n")


if __name__ == "__main__":
    main()
