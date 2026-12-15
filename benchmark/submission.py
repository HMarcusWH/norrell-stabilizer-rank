"""Check one data-only entry, or all published entries. Never execute submitted code."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from statistics import median

from . import freeze, referee, scoring, workloads
from .witness import WitnessLimit, load_witness, verify_witness

ROOT = Path(__file__).resolve().parents[1]
COMMON = {"submission.json", "results.json", "methodology.md", "negative-results.md",
          "capabilities.md"}
MEASURES = {"setup_ns", "wall_ns", "cpu_ns", "peak_bytes"}


def _unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate JSON key")
    return obj


def _decode(data):
    return json.loads(data, object_pairs_hook=_unique)


def _require(obj, fields):
    if not isinstance(obj, dict) or set(obj) != fields:
        raise ValueError(f"expected exactly {sorted(fields)}")


def _text(value):
    return isinstance(value, str) and value.strip()


def _metadata(data):
    schema = _decode((ROOT / "benchmark/submission.schema.json").read_text())
    _require(data, set(schema["required"]))
    for field, rule in schema["properties"].items():
        value = data[field]
        if (not _text(value) or value != rule.get("const", value)
                or value not in rule.get("enum", [value])
                or ("pattern" in rule and not re.search(rule["pattern"], value))):
            raise ValueError(f"invalid metadata field {field}")


def _files(folder):
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError(f"expected submission directory: {folder}")
    files = {}
    for path in folder.rglob("*"):
        if path.is_symlink() or not (path.is_dir() or path.is_file()):
            raise ValueError(f"invalid submission path: {path}")
        if path.is_file() and path != folder / "SHA256SUMS":
            name = path.relative_to(folder).as_posix()
            if not re.fullmatch(r"[a-z0-9./_-]+", name):
                raise ValueError(f"invalid submission filename: {name}")
            files[name] = path
    return files


def _sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def manifest(folder):
    return "".join(f"{_sha(path)}  {name}\n" for name, path in sorted(_files(folder).items()))


def _read(path):
    return _decode(path.read_text(encoding="utf-8"))


def _measurements(perf, arms):
    _require(perf, {"hardware", "environment", "budget", "runs"})
    if not all(_text(perf[key]) for key in ("hardware", "environment", "budget")):
        raise ValueError("describe the execution conditions")
    runs = perf["runs"]
    if not isinstance(runs, list) or not 3 <= len(runs) <= 30:
        raise ValueError("expected 3 to 30 repetitions")
    for run in runs:
        _require(run, set(arms))
        for row in run.values():
            _require(row, MEASURES)
            if (any(type(n) is not int or n < 0 for n in row.values())
                    or not row["wall_ns"] or not row["peak_bytes"]):
                raise ValueError("invalid performance counters")
    return runs


def _support(folder, track, tasks, expected):
    arms = ["solver"] if track == "C" else ["before", "after"]
    expected.add("performance.json")
    runs = _measurements(_read(folder / "performance.json"), arms)
    summary = {}
    for arm in arms:
        totals, cold, counts = [], [], []
        for i, run in enumerate(runs, 1):
            name = f"certificates/{arm}-{i}.jsonl"
            expected.add(name)
            with (folder / name).open(encoding="utf-8") as stream:
                counts.append(workloads.verify(tasks, map(_decode, stream)))
            totals.append(run[arm]["wall_ns"])
            cold.append(totals[-1] + run[arm]["setup_ns"])
        summary[arm] = {"certified_counts": counts, "reported_median_wall_ns": median(totals),
                        "reported_median_cold_ns": median(cold)}
    if track == "E":
        summary["paired_change_in_resolved"] = [
            a["UNRESOLVED"] - b["UNRESOLVED"] for a, b in zip(
                summary["before"]["certified_counts"], summary["after"]["certified_counts"])]
    return summary


def check(folder, protocol_sha256=None):
    files = _files(folder)
    digest_file = folder / "SHA256SUMS"
    if digest_file.read_bytes() != manifest(folder).encode():
        raise ValueError("SHA256SUMS mismatch")
    meta = _read(folder / "submission.json")
    _metadata(meta)
    track = meta["track"]
    results = _read(folder / "results.json")
    expected = COMMON.copy()
    for name in COMMON:
        if name.endswith(".md") and not (folder / name).read_text(encoding="utf-8").strip():
            raise ValueError(f"empty {name}")
    if protocol_sha256 is not None and (meta["protocol"] == "pilot" or meta["protocol"] != protocol_sha256):
        raise ValueError("wrong protocol digest")
    if meta["protocol"] != "pilot":
        expected.update({"freeze.json", "terms.md"})
        if _sha(folder / "freeze.json") != meta["protocol"]:
            raise ValueError("wrong freeze.json digest")
        freeze.validate(_read(folder / "freeze.json"), (folder / "terms.md").read_bytes(),
                        track, _sha(folder / "workload.json") if track in freeze.STAGES else None)
    if track in ("A", "B"):
        _require(results, {"copies", "terms"})
        expected.add("witnesses/product.json")
        m, r = verify_witness(load_witness(folder / "witnesses/product.json"))
        if any(type(n) is not int for n in results.values()) or (m, r) != (results["copies"], results["terms"]):
            raise ValueError("claim differs from verified witness")
        metrics = scoring.score(m, r)
    else:
        _require(results, {"workload_sha256"})
        expected.add("workload.json")
        digest = _sha(folder / "workload.json")
        if digest != results["workload_sha256"]:
            raise ValueError("wrong workload digest")
        tasks = _read(folder / "workload.json")
        if track == "D":
            expected.add("verdicts.json")
            metrics = referee.verify(referee.derive_key(tasks), _read(folder / "verdicts.json"))
        else:
            metrics = _support(folder, track, tasks, expected)
    if set(files) != expected:
        raise ValueError(f"unexpected submission files: {sorted(set(files) ^ expected)}")
    return {"participant": meta["participant"], "track": track, "protocol": meta["protocol"],
            "manifest_sha256": _sha(digest_file), "metrics": metrics}


def published():
    root = ROOT / "submissions"
    if root.is_symlink():
        raise ValueError("expected submissions directory")
    for entry in sorted(root.iterdir()):
        if entry.name == "README.md" and not entry.is_symlink() and entry.is_file():
            continue
        if not re.fullmatch("[a-z0-9][a-z0-9-]*", entry.name):
            raise ValueError(f"unexpected submission path: {entry}")
        yield check(entry)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="command", required=True)
    modes.add_parser("manifest").add_argument("entry", type=Path)
    verify = modes.add_parser("check")
    verify.add_argument("entry", type=Path, nargs="?")
    verify.add_argument("--protocol-sha256", help="expected digest from the organizer")
    args = parser.parse_args()
    try:
        if args.command == "manifest":
            print(manifest(args.entry), end="")
        elif args.entry:
            print(json.dumps(check(args.entry, args.protocol_sha256), indent=2))
        elif args.protocol_sha256:
            parser.error("specify one entry when supplying a protocol digest")
        else:
            print(json.dumps({"submissions": list(published())}, indent=2))
    except WitnessLimit as exc:
        parser.exit(3, f"inconclusive: {exc}\n")
    except (ValueError, OSError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
