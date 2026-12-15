"""Exact comparisons with the Norrell campaigns. A count alone certifies no witness."""

import argparse
import csv
import json
import sys
from functools import cache
from math import comb, prod

from .archive import ROOT, SNAPSHOT

RESULTS = ROOT / "results"
LIMIT = 1000
SAMPLE = (1, 2, 3, 4, 5, 7, 8, 10, 11, 12, 13, 16, 17, 19, 20, 21, 23, 33, 42, 100)
FIELDS = ("copies", "hunt_family", "baseline", "round1", "round2", "strict_target")


@cache
def hunt_family(m):
    """Minimum of R(t,s) with 3t+s=m, before adding any supplementary blocks."""
    def count(t, s):
        # Subtract choices omitting at most two blocks from the full weighted sum.
        low = sum(comb(t, i) * comb(s, j) * 3 ** (t - i)
                  for i in range(min(t, 2) + 1) for j in range(3 - i))
        return 3 ** (t + 1) + 4**t * 2**s - low

    return min(count(t, m - 3*t) for t in range(m // 3 + 1))


def strict_target(m):
    """Largest r with r**21 < 10552**m, including when m is a multiple of 21."""
    n = 10552**m - 1
    # Integer Newton iteration for floor(n**(1/21)), starting above the root.
    x = 1 << ((n.bit_length() + 20) // 21)
    while True:
        y = (20*x + n // x**20) // 21
        if y >= x:
            return x
        x = y


def _closure(blocks):
    best = [1]  # The empty product is a sentinel, never a scored case.
    for m in range(1, LIMIT + 1):
        best.append(min(best[m-k] * r for k, r in blocks.items() if k <= m))
    return best


def _verify_csv(path, blocks, columns):
    """Check all scores and every proposed tensor partition, allowing ties."""
    with path.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != LIMIT + 1:
        raise ValueError(f"{path}: expected rows 0 through {LIMIT}")
    for m, row in enumerate(rows):
        if row["m"] != str(m) or any(row[k] != str(v[m]) for k, v in columns.items()):
            raise ValueError(f"{path}: inconsistent bound or index at m={m}")
        parts = [int(s) for s in row["blocks"].split("+")] if row["blocks"] else []
        if sum(parts) != m or prod(blocks[k] for k in parts) != columns["tensor_bound"][m]:
            raise ValueError(f"{path}: invalid tensor partition at m={m}")


def _read(path):
    return json.loads(path.read_text(encoding="utf-8"))


@cache
def _references():
    """Rebuild the four frozen tensor tables, including the intermediate one."""
    manifest = _read(RESULTS / "references.json")
    if manifest["archive_commit"] != SNAPSHOT:
        raise ValueError("Reference archive commit differs from the frozen snapshot")
    records = manifest["references"]
    for entry in records.values():
        for path in entry.values():
            if not (ROOT / path).is_file():
                raise ValueError(f"Missing archive reference: {path}")

    blocks = {m: hunt_family(m) for m in range(1, 101)}
    blocks.update({1: 2, 4: 7})  # Known single and four-copy constructions.
    tables = {}
    for name in ("baseline", "round1"):
        record = records[name]
        data = _read(ROOT / record["catalogue"])
        for w in data["extra_witness_sources"]:
            k = w["size"]
            blocks[k] = min(blocks[k], w["count"])
        if blocks != {b["size"]: b["count"] for b in data["blocks"]}:
            raise ValueError(f"{name}: inconsistent single-block catalogue")
        tables[name] = _closure(blocks)
        single = [blocks.get(m, "") for m in range(LIMIT + 1)]
        _verify_csv(ROOT / record["table"], blocks,
                    {"tensor_bound": tables[name], "best_single_family": single})

    # Both Round 2 searches extend the same Round 1 catalogue independently.
    for name, variant in (("intermediate", "inherited_plus_fiber"),
                          ("round2", "second_generation_plus_fiber")):
        record = records[name]
        proposals = _read(ROOT / record["catalogue"])["variants"][variant]["best_by_copies"]
        extended = {m: min(r, proposals[str(m)]["rank_bound"]) for m, r in blocks.items()}
        tables[name] = _closure(extended)
        expected = {"previous_tensor_bound": tables["round1"], "tensor_bound": tables[name]}
        if name == "round2":
            expected["first_generation_tensor_bound"] = tables["intermediate"]
        _verify_csv(ROOT / record["table"], extended, expected)
    return tables


def _row(m):
    tables = _references()
    return dict(copies=m, hunt_family=hunt_family(m), baseline=tables["baseline"][m],
                round1=tables["round1"][m], round2=tables["round2"][m],
                strict_target=strict_target(m))


def score(m, r):
    """Compare a claimed positive integer term count, without adjudicating its proof."""
    if type(m) is not int or not 1 <= m <= LIMIT:
        raise ValueError(f"copies must be an integer from 1 through {LIMIT}")
    if type(r) is not int or r < 1:
        raise ValueError("terms must be a positive integer")
    row = _row(m)
    return {**row, "terms": r,
            "improves_baseline": r < row["baseline"],
            "improves_round1": r < row["round1"],
            "improves_round2": r < row["round2"],
            "improves_hunt_exponent": r**21 < 10552**m}


def check():
    """Validate all reference rows and the checked-in sample."""
    with (RESULTS / "reference.csv").open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if rows != [{k: str(v) for k, v in _row(m).items()} for m in SAMPLE]:
        raise ValueError("Invalid reference.csv sample")
    for m in range(1, LIMIT + 1):
        row = _row(m)
        t = row["strict_target"]
        if not (t**21 < 10552**m <= (t+1)**21 and
                t < row["round2"] <= row["round1"] <= row["baseline"]):
            raise ValueError(f"Reference comparison failed at m={m}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("check", help="verify the frozen reference arithmetic")
    commands.add_parser("table", help="write the full comparison CSV to stdout")
    candidate = commands.add_parser("score", help="compare counts only")
    candidate.add_argument("copies", type=int)
    candidate.add_argument("terms", type=int)
    args = parser.parse_args()
    try:
        if args.command == "score":
            print(json.dumps(score(args.copies, args.terms), indent=2))
        elif args.command == "table":
            writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator="\n")
            writer.writeheader()
            writer.writerows(_row(m) for m in range(1, LIMIT + 1))
        else:
            check()
            print(f"Reference arithmetic passed for copies 1 through {LIMIT}.")
    except (OSError, KeyError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
