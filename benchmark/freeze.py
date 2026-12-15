"""Prepare, or reproduce, a private experiment and its public digest commitments."""
import argparse
import hashlib
import json
import platform
import re
import secrets
from pathlib import Path

from . import archive, referee, workloads

STAGES = {"C": "competition", "D": "challenge", "E": "transfer"}
DIGESTS = {"terms", "seed", "competition", "transfer", "challenge", "key_commitment"}


def digest(data):
    return hashlib.sha256(data).hexdigest()


def validate(record, terms, track, workload_digest):
    if (not isinstance(record, dict)
            or set(record) != {"schema", "commit", "python"} | DIGESTS
            or record["schema"] != "norrell-freeze/v1"
            or any(not isinstance(value, str) or not value.strip() for value in record.values())
            or not re.fullmatch("[0-9a-f]{40}", record["commit"])
            or any(not re.fullmatch("[0-9a-f]{64}", record[k]) for k in DIGESTS)):
        raise ValueError("invalid protocol record")
    if record["terms"] != digest(terms) or not terms.decode().strip():
        raise ValueError("wrong experiment terms")
    if track in STAGES and record[STAGES[track]] != workload_digest:
        raise ValueError("workload differs from frozen track")


def prepare(terms, seed, out, commit):
    out = Path(out).resolve()
    if out.is_relative_to(archive.ROOT):
        raise ValueError("choose a new private directory outside the checkout")
    if not terms.decode().strip() or len(seed) != 32:
        raise ValueError("provide agreed terms and a 32-byte seed")
    out.mkdir(mode=0o700)
    (out / "seed.bin").write_bytes(seed)
    (out / "terms.md").write_bytes(terms)
    # Derive separate seeds so learning one task generator's seed does not expose the other.
    workloads.generate(hashlib.sha256(b"support" + seed).digest(), out / "tasks")
    referee_seed = hashlib.sha256(b"referee" + seed).digest()
    challenge, key = referee.generate(referee_seed)
    record = dict(schema="norrell-freeze/v1", commit=commit, python=platform.python_version(),
                  terms=digest(terms), seed=digest(seed))
    for stage in ("competition", "transfer"):
        record[stage] = digest((out / "tasks" / f"{stage}.json").read_bytes())
    for name, obj in (("challenge", challenge), ("key", key)):
        data = (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()
        (out / f"{name}.json").write_bytes(data)
        if name == "key":
            record["key_commitment"] = referee.key_commitment(referee_seed, data)
        else:
            record[name] = digest(data)
    validate(record, terms, "A", None)
    data = (json.dumps(record, sort_keys=True, indent=2) + "\n").encode()
    (out / "freeze.json").write_bytes(data)
    return digest(data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("terms", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--seed-file", type=Path, help="replay only, outside checkout")
    args = parser.parse_args()
    try:
        archive.check()
        if archive._git(archive.ROOT, "status", "--porcelain", "--", "benchmark", "results"):
            raise ValueError("commit or discard local benchmark and results edits first")
        if args.seed_file and args.seed_file.resolve().is_relative_to(archive.ROOT):
            raise ValueError("keep the seed outside this checkout")
        seed = args.seed_file.read_bytes() if args.seed_file else secrets.token_bytes(32)
        value = prepare(args.terms.read_bytes(), seed, args.out, archive._git(archive.ROOT, "rev-parse", "HEAD"))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print("Publish only terms.md and freeze.json before the run.")
    print(value, " freeze.json")


if __name__ == "__main__":
    main()
