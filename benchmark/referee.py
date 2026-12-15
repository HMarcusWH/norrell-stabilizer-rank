"""Generate and score a small exact-witness challenge for independent referees."""
import argparse
import hashlib
import hmac
import json
from pathlib import Path

from .witness import WitnessLimit, verify_witness

ROOT = Path(__file__).resolve().parents[1]
SOURCES = (
    ROOT / "round 1/norrell_work/phase_search/N-m7-mixed-upper-26.json",
    ROOT / "round 2/block_search/N-m12-fiber-upper-230.json",
)


def _variant(base, digest, change):
    """Apply local phase changes fixing A, then optionally corrupt one term."""
    m = base["copies"]
    sites = sorted(range(m), key=lambda i: digest(f"site:{i}"))
    shifts = [digest(f"shift:{i}")[0] % 3 for i in range(m)]
    terms = []
    for (a, b), word in base["terms"]:
        # P_j -> P_(j+k), B -> omega^k B. Absorb B phases into the scalar.
        power = sum(shifts[i] for i in sites if word[i] == 3)
        for _ in range(power % 3):
            a, b = -b, a - b
        atoms = [3 if word[i] == 3 else (word[i] + shifts[i]) % 3 for i in sites]
        terms.append([[a, b], atoms])
    order = sorted(range(len(terms)), key=lambda i: digest(f"term:{i}"))
    terms = [terms[i] for i in order]
    index = int.from_bytes(digest("index"), "big") % len(terms)
    a, b = terms[index][0]
    if change == "sign":
        terms[index][0] = [-a, -b]
    elif change == "phase":
        terms[index][0] = [-b, a - b]
    elif change == "omit":
        del terms[index]
    elif change == "duplicate":
        terms[index] = terms[index - 1]
    result = {k: base[k] for k in ("schema", "copies", "denominator", "atom_order")}
    return dict(result, terms=terms, rank_bound=len(terms))


def generate(seed):
    if len(seed) < 32:
        raise ValueError("use at least 32 random bytes for the seed")
    challenge, key = {}, {}
    for path in SOURCES:
        base = json.loads(path.read_bytes())
        for i, change in enumerate([None] * 4 + ["sign", "phase", "omit", "duplicate"]):
            def digest(label):
                domain = f"referee/v1/{path.name}/{i}/{label}"
                return hmac.digest(seed, domain.encode(), "sha256")

            uid = digest("id").hex()[:32]
            if uid in challenge:
                raise ValueError("ID collision")
            challenge[uid] = _variant(base, digest, change)
            key[uid] = "REJECT" if change else "ACCEPT"
    if derive_key(challenge) != key:
        raise ValueError("mutation and exact check disagree")
    return dict(sorted(challenge.items())), dict(sorted(key.items()))


def derive_key(challenge):
    """For replay after the verdicts have been frozen."""
    if not isinstance(challenge, dict) or not challenge:
        raise ValueError("expected a nonempty challenge")
    key = {}
    for uid, witness in challenge.items():
        try:
            verify_witness(witness)
            key[uid] = "ACCEPT"
        except WitnessLimit:
            raise  # An exhausted checker cannot label a case.
        except ValueError:
            key[uid] = "REJECT"
    return key


def verify(key, verdicts):
    """Require one verdict per ID. An abstention is neither right nor wrong."""
    if (not isinstance(key, dict) or not key or not isinstance(verdicts, dict)
            or key.keys() != verdicts.keys()):
        raise ValueError("expected identical, nonempty ID sets")
    counts = dict(true_accept=0, true_reject=0, false_accept=0, false_reject=0, unresolved=0)
    for uid, expected in key.items():
        actual = verdicts[uid]
        if not isinstance(uid, str) or not uid or expected not in ("ACCEPT", "REJECT"):
            raise ValueError("invalid answer key")
        if actual == "UNRESOLVED":
            counts["unresolved"] += 1
        elif actual in ("ACCEPT", "REJECT"):
            prefix = "true_" if actual == expected else "false_"
            counts[prefix + actual.lower()] += 1
        else:
            raise ValueError(f"invalid verdict for {uid}")
    return counts


def key_commitment(seed, data):
    """A plain hash would allow enumerating the small set of possible keys."""
    return hmac.digest(seed, b"norrell-referee-key/v1:" + data, "sha256").hex()


def _unique(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("duplicate ID")
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_subparsers(dest="mode", required=True)
    gen = modes.add_parser("generate")
    gen.add_argument("--seed-file", type=Path, required=True)
    gen.add_argument("--out", type=Path, required=True)
    score = modes.add_parser("score")
    score.add_argument("key", type=Path)
    score.add_argument("verdicts", type=Path)
    args = parser.parse_args()
    try:
        if args.mode == "score":
            data = [json.loads(p.read_bytes(), object_pairs_hook=_unique)
                    for p in (args.key, args.verdicts)]
            print(json.dumps(verify(*data), sort_keys=True))
            return
        dest = args.out.resolve()
        if dest.is_relative_to(ROOT) or args.seed_file.resolve().is_relative_to(ROOT):
            raise ValueError("keep seed and outputs outside this checkout")
        seed = args.seed_file.read_bytes()
        challenge, key = generate(seed)
        dest.mkdir(mode=0o700)
        for name, obj in (("challenge.json", challenge), ("key.json", key)):
            data = (json.dumps(obj, sort_keys=True, separators=(",", ":")) + "\n").encode()
            (dest / name).write_bytes(data)
            if name == "key.json":
                print(key_commitment(seed, data), "key commitment")
            else:
                print(hashlib.sha256(data).hexdigest(), name)
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
