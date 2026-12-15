"""Generate blind Norrell support tasks and replay exact feasibility certificates."""
import argparse
import hashlib
import itertools
import json
import operator
import random
import re
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "round 2" / "controller"
PRIME = 1009
OMEGA = ((1, 0), (0, 1), (-1, -1))
SITES, SIZES = (3, 4, 5), (3, 5, 7)


def _encode(data):
    return json.dumps(data, sort_keys=True, separators=(",", ":")).encode()


def _object(pairs):
    data = dict(pairs)
    if len(data) != len(pairs):
        raise ValueError("duplicate JSON key")
    return data


def _fingerprint(words):
    """Match the archived orbit under site permutations and a common phase."""
    m = len(words[0])
    representative = min(
        tuple(sorted(tuple((w[i] + shift) % 3 if w[i] < 3 else 3 for i in perm)
                     for w in words))
        for perm in itertools.permutations(range(m)) for shift in range(3)
    )
    return hashlib.sha256(repr((m, representative)).encode()).hexdigest()


def _multiply(x, y):
    a, b = x
    c, d = y
    return a*c - b*d, a*d + b*c - b*d


def _column(word, scale):
    vec = [(scale, 0)]
    for atom in word:
        vec = [q for z in vec for q in (
            ((0, 0), z) if atom == 3 else (z, _multiply(z, OMEGA[atom]))
        )]
    return vec


def _target(rng, columns, kind):
    target = [(0, 0)] * len(columns[0])
    if kind in (0, 1):
        coefficients = [tuple(rng.choices(range(-2, 3), k=2)) for _ in columns]
        for i, row in enumerate(zip(*columns)):
            products = [_multiply(a, b) for a, b in zip(row, coefficients)]
            target[i] = tuple(map(sum, zip(*products)))
        if kind == 1:  # Perturb the last coordinate. Feasibility is still unknown.
            target[-1] = tuple(a + 1 for a in target[-1])
    else:
        target[0] = (1, 0)
        if kind == 3:
            target[-1] = _multiply((rng.choice((-4, -1, 1, 4)), 0), rng.choice(OMEGA))
    return target


def _corpus(rng, count, used):
    tasks = []
    for m, k in itertools.product(SITES, SIZES):
        atoms = list(itertools.product(range(4), repeat=m))
        scales = [PRIME if i % 10 == 0 else 1 for i in range(count)]
        rng.shuffle(scales)
        for i, scale in enumerate(scales):
            while True:
                support = sorted(rng.sample(atoms, k))
                key = _fingerprint(support)
                if key not in used:
                    used.add(key)
                    break
            columns = [_column(w, scale) for w in support]
            task = dict(m=m, k=k, support=support, column_scale=scale,
                        target=_target(rng, columns, i % 4))
            task["id"] = hashlib.sha256(_encode(task)).hexdigest()
            tasks.append(task)
    rng.shuffle(tasks)
    return tasks


def _published(stem):
    data = (ARCHIVE / f"{stem}.json").read_bytes()
    freeze = json.loads((ARCHIVE / "freeze.json").read_bytes())
    if hashlib.sha256(data).hexdigest() != freeze[stem + "_sha256"]:
        raise ValueError("published corpus differs from Round 2 freeze")
    return json.loads(data)


def _outside(path):
    resolved = Path(path).resolve()
    if resolved.is_relative_to(ROOT):
        raise ValueError("keep seed and outputs outside this checkout")
    return resolved


def generate(seed, out, per_bucket=20):
    out = _outside(out)
    if len(seed) < 32 or not 1 <= per_bucket <= 100:
        raise ValueError("use at least 32 seed bytes and 1..100 tasks per bucket")
    out.mkdir(mode=0o700)  # No overwrite or implicit creation of parent directories.
    used = {task["family_fingerprint"] for stem in ("calibration", "evaluation")
            for task in _published(stem)}
    manifest = {"per_bucket": per_bucket, "seed_sha256": hashlib.sha256(seed).hexdigest()}
    for stage in ("competition", "transfer"):
        rng = random.Random(hashlib.sha256(stage.encode() + seed).digest())
        data = _encode(_corpus(rng, per_bucket, used)) + b"\n"
        (out / f"{stage}.json").write_bytes(data)
        manifest[stage + "_sha256"] = hashlib.sha256(data).hexdigest()
    (out / "manifest.json").write_bytes(_encode(manifest) + b"\n")
    return manifest


def _matrix(task):
    columns = [_column(w, task["column_scale"]) for w in task["support"]]
    rows = []
    for coord in zip(*columns):
        a, b = zip(*coord)
        rows.extend((a + tuple(-x for x in b), b + tuple(x-y for x, y in coord)))
    return rows, list(itertools.chain.from_iterable(task["target"]))


def _modular(rows, rhs):
    """Prove full column rank AND an extra augmented pivot mod 1009."""
    matrix = [[*r, b] for r, b in zip(rows, rhs)]
    for i in range(len(rows[0]) + 1):
        pivot = next((j for j in range(i, len(rows)) if matrix[j][i] % PRIME), None)
        if pivot is None:
            return False
        matrix[i], matrix[pivot] = matrix[pivot], matrix[i]
        inv = pow(matrix[i][i], -1, PRIME)
        for j in range(i + 1, len(rows)):
            factor = inv * matrix[j][i] % PRIME
            if factor:
                matrix[j] = [(x-factor*y) % PRIME for x, y in zip(matrix[j], matrix[i])]
    return True


def _vector(cert, size):
    kind = cert["kind"]
    vector = cert.get(kind)
    if (set(cert) != {"kind", kind} or not isinstance(vector, list) or len(vector) != size
            or not all(isinstance(x, str) and re.fullmatch(r"-?[0-9]{1,1234}(/[1-9][0-9]{0,1233})?", x)
                       for x in vector)):
        raise ValueError("expected an exact rational vector of the specified dimension")
    return list(map(Fraction, vector))


def _dot(lhs, rhs):
    return sum(map(operator.mul, lhs, rhs))


def _check(task, disposition, cert):
    if disposition == "UNRESOLVED":
        return cert is None
    if not isinstance(cert, dict):
        return False
    rows, rhs = _matrix(task)
    n = len(rows[0])
    if cert.get("kind") == "point" and disposition == "FEASIBLE":
        x = _vector(cert, n)
        return all(_dot(row, x) == b for row, b in zip(rows, rhs))
    if cert.get("kind") == "left" and disposition == "INFEASIBLE":
        y = _vector(cert, len(rows))
        return _dot(rhs, y) != 0 and all(_dot(col, y) == 0 for col in zip(*rows))
    if cert.get("kind") == "modular" and disposition == "INFEASIBLE":
        expected = dict(kind="modular", prime=PRIME, rank=n, augmented_rank=n+1)
        return _encode(cert) == _encode(expected) and _modular(rows, rhs)
    return False


def _validate(task):
    if not isinstance(task, dict) or set(task) != {"id", "k", "m", "column_scale", "target", "support"}:
        raise ValueError("incorrect task fields")
    m, k, scale = task["m"], task["k"], task["column_scale"]
    if (not all(type(n) is int for n in (m, k, scale))
            or m not in SITES or k not in SIZES or scale not in (1, PRIME)):
        raise ValueError("invalid task dimensions or scaling")
    for data, length, width, lo, hi in ((task["support"], k, m, 0, 3),
                                        (task["target"], 2**m, 2, -100000, 100000)):
        if not (isinstance(data, list) and len(data) == length and all(
            isinstance(row, list) and len(row) == width
            and all(type(x) is int and lo <= x <= hi for x in row) for row in data
        )):
            raise ValueError("invalid task support or target")
    if len(set(map(tuple, task["support"]))) != k:
        raise ValueError("duplicate support column")
    body = {key: value for key, value in task.items() if key != "id"}
    if hashlib.sha256(_encode(body)).hexdigest() != task["id"]:
        raise ValueError("task ID does not match contents")


def verify(tasks, answers):
    if not isinstance(tasks, list) or not tasks:
        raise ValueError("expected a nonempty task list")
    pending = {}
    counts = dict(FEASIBLE=0, INFEASIBLE=0, UNRESOLVED=0)
    for task in tasks:
        _validate(task)
        if task["id"] in pending:
            raise ValueError("duplicate task ID")
        pending[task["id"]] = task
    for answer in answers:
        if not isinstance(answer, dict) or set(answer) != {"id", "disposition", "certificate"}:
            raise ValueError("incorrect answer fields")
        key, status = answer["id"], answer["disposition"]
        if not isinstance(key, str) or key not in pending:
            raise ValueError("unknown or repeated answer ID")
        if not _check(pending.pop(key), status, answer["certificate"]):
            raise ValueError(f"invalid disposition or certificate for {key}")
        counts[status] += 1
    if pending:
        raise ValueError(f"{len(pending)} missing answers")
    return counts


def replay():
    """Read published artifacts directly. Never import or execute the archived runner."""
    tasks = {t["id"]: t for t in _published("evaluation")}
    reference = {}
    traces = sorted(ARCHIVE.glob("trace_r*.jsonl"))
    if len(traces) != 18 or len(tasks) != 180:
        raise ValueError("incomplete evaluation corpus")
    for trace in traces:
        outcomes = {}
        for line in trace.read_bytes().splitlines():
            record = json.loads(line, object_pairs_hook=_object)
            key, status = record["id"], record["disposition"]
            if (key in outcomes or key not in tasks
                    or tasks[key]["family_fingerprint"] != record["family_fingerprint"]
                    or not _check(tasks[key], status, record["certificate"])):
                raise ValueError(f"invalid archived record in {trace.name}")
            outcomes[key] = status
        if (len(outcomes) != len(tasks) or list(outcomes.values()).count("FEASIBLE") != 47
                or list(outcomes.values()).count("INFEASIBLE") != 133
                or (reference and outcomes != reference)):
            raise ValueError(f"inconsistent outcomes in {trace.name}")
        reference = outcomes
    return dict(traces=len(traces), tasks=len(tasks), certificates=len(traces)*len(tasks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("replay")
    gen = commands.add_parser("generate")
    gen.add_argument("--seed-file", required=True, type=Path)
    gen.add_argument("--out", required=True, type=Path)
    gen.add_argument("--per-bucket", type=int, default=20)
    check = commands.add_parser("verify")
    check.add_argument("tasks", type=Path)
    check.add_argument("answers", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "replay":
            result = replay()
        elif args.command == "generate":
            result = generate(_outside(args.seed_file).read_bytes(), args.out, args.per_bucket)
        else:
            tasks = json.loads(args.tasks.read_bytes(), object_pairs_hook=_object)
            with args.answers.open(encoding="utf-8") as handle:
                result = verify(tasks, (json.loads(s, object_pairs_hook=_object) for s in handle))
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
