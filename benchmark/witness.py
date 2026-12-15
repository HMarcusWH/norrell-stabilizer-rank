"""Exact, solver-independent check of explicit Norrell product witnesses."""

import argparse
import json
from pathlib import Path

V1 = ["P0", "P1", "P2", "B"]
V2 = V1 + ["E0", "E1", "C10", "C11", "C12", "C20", "C21", "C22"]
ORDERS = {"norrell-product-witness/v1": V1, "norrell-product-witness/v2": V2}
ROOTS = ((1, 0), (0, 1), (-1, -1))  # 1, omega, omega^2 in Z[omega]
ZERO = (0, 0)
FIELDS = {"schema", "copies", "rank_bound", "denominator", "atom_order", "terms"}
# Historical construction notes do not participate in the identity.
NOTES = {"source", "block_sizes", "denominator_exponent", "raw_terms",
         "refined_macro_indices", "conditional_fibers_replaced",
         "coefficient_ring", "unnormalized_target"}


class WitnessLimit(ValueError):
    """The input exceeds the reference checker's budget. The result is unknown."""


def _columns(extended):
    """Expand each site into A, B (v1), or A, B, E0 with denominator 3 (v2)."""
    if not extended:
        return [((1, 0), root) for root in ROOTS] + [(ZERO, (1, 0))]
    columns = [((3, 0), (3*a, 3*b)) for a, b in ROOTS]
    columns.extend([(ZERO, (3, 0)), (ZERO, ZERO, (3, 0)),
                    ((1, 0), (-2, 0), (-3, 0))])
    # 3*(1,x,y) = (x-y)*A + (-2*x-y)*B + (3-3*x)*E0.
    for a, b in ROOTS[1:]:
        for c, d in ROOTS:
            columns.append(((a-c, b-d), (-2*a-c, -2*b-d), (3-3*a, -3*b)))
    return columns


def _contract(terms, copies, columns):
    """Change one site at a time, combining identical words before continuing."""
    for i in range(copies):
        expanded = {}
        for word, (a, b) in terms.items():
            left, right = word[:i], word[i+1:]
            for site, (c, d) in enumerate(columns[word[i]]):
                if (c, d) == ZERO:
                    continue
                key = left + bytes([site]) + right
                x, y = expanded.get(key, ZERO)
                # (a+b*w)*(c+d*w), with w^2 = -1-w.
                expanded[key] = (x + a*c - b*d, y + a*d + b*c - b*d)
            if len(expanded) > 250_000:
                raise WitnessLimit("intermediate expansion exceeds 250,000 words")
        terms = {k: v for k, v in expanded.items() if v != ZERO}
    return terms


def verify_witness(obj) -> tuple[int, int]:
    """Return (copies, nonzero distinct terms) on an exact match, else raise ValueError."""
    if type(obj) is not dict or not FIELDS <= obj.keys() <= FIELDS | NOTES:
        raise ValueError("missing or unexpected witness fields")
    schema = obj["schema"]
    if type(schema) is not str or schema not in ORDERS or obj["atom_order"] != ORDERS[schema]:
        raise ValueError("unknown schema or incorrect atom order")
    if "coefficient_ring" in obj and obj["coefficient_ring"] != "Z[omega], omega^2+omega+1=0":
        raise ValueError("incorrect coefficient ring")
    if "unnormalized_target" in obj and obj["unnormalized_target"] != "A^m; A=(1,1,-2)":
        raise ValueError("incorrect target")
    copies, rank, den = obj["copies"], obj["rank_bound"], obj["denominator"]
    if any(type(n) is not int or n < 1 for n in (copies, rank, den)):
        raise ValueError("copies, rank_bound, denominator must be positive integers")
    if type(obj["terms"]) is not list or rank != len(obj["terms"]):
        raise ValueError("rank_bound must equal the number of terms")
    if copies > 64 or rank > 100_000 or den.bit_length() > 256:
        raise WitnessLimit("input exceeds reference checker bounds")

    terms = {}
    for term in obj["terms"]:
        if type(term) is not list or len(term) != 2:
            raise ValueError("expected [coefficient, word]")
        pair, word = term
        if (type(pair) is not list or len(pair) != 2
                or any(type(n) is not int for n in pair) or pair == [0, 0]):
            raise ValueError("expected nonzero pair of integers")
        if any(n.bit_length() > 256 for n in pair):
            raise WitnessLimit("coefficient exceeds 256 bits")
        if (type(word) is not list or len(word) != copies
                or any(type(n) is not int or not 0 <= n < len(ORDERS[schema]) for n in word)):
            raise ValueError("invalid atom index or word length")
        key = bytes(word)
        if key in terms:
            raise ValueError("duplicate product word")
        terms[key] = tuple(pair)

    extended = obj["atom_order"] == V2
    expected = den * (3**copies if extended else 1)
    if _contract(terms, copies, _columns(extended)) != {bytes(copies): (expected, 0)}:
        raise ValueError("witness does not equal the target tensor")
    return copies, rank


def _unique(items):
    obj = dict(items)
    if len(obj) != len(items):
        raise ValueError("duplicate JSON key")
    return obj


def _reject_constant(token):
    raise ValueError(f"invalid JSON number: {token}")


def load_witness(path):
    """Read a witness, rejecting duplicate JSON keys before verification."""
    with Path(path).open("rb") as stream:
        raw = stream.read(8 * 1024**2 + 1)
    if len(raw) > 8 * 1024**2:
        raise WitnessLimit("witness file exceeds 8 MiB")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique, parse_constant=_reject_constant)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("path", type=Path)
    args = parser.parse_args()
    try:
        copies, rank = verify_witness(load_witness(args.path))
    except WitnessLimit as exc:
        parser.exit(3, f"inconclusive: {exc}\n")
    except (OSError, ValueError, RecursionError) as exc:
        parser.error(str(exc))
    print(json.dumps({"copies": copies, "rank_bound": rank}))


if __name__ == "__main__":
    main()
