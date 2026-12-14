#!/usr/bin/env python3
"""Frozen native RACR feasibility benchmark; no language-model calls.

ENCABULATOR_ROOT selects the pinned checkout.  Every policy receives the same
systems and exact/modular implementations.  This measures routing/verification,
not discovery.  Run `prepare`, then `calibrate`, then `evaluate`, or `all`.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import itertools
import json
import os
import random
import sys
import time
from collections import Counter, defaultdict
from fractions import Fraction as F
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("ENCABULATOR_ROOT", "/workspace/scratch/cc7d9adfeafd/encabulator"))
ENGINE = REPO / "companions/discovery/discover.py"
EXPECTED = "163c05ac8d31b93261c0d9a2c884bd989cb9e1061d59d590e65302efd8429399"
assert hashlib.sha256(ENGINE.read_bytes()).hexdigest() == EXPECTED
spec = importlib.util.spec_from_file_location("racr_encabulator_discover", ENGINE)
engine = importlib.util.module_from_spec(spec)
sys.modules[spec.name] = engine
spec.loader.exec_module(engine)
Work, ObservationFactor, LimitReached = engine.Work, engine.ObservationFactor, engine.LimitReached

PRIME = 1009
MAX_WORK, MAX_BITS, MAX_REFINEMENTS = 2_000_000, 4096, 3
ROUTES = ("full", "modular", "projected")
POLICIES = ("anchor", "fixed_modular", "fixed_projected", "greedy", "racr", "racr_no_memory")
BUDGETS = (0.02, 0.1, 0.25, 1.0, 5.0, 15.0, 60.0)
ZERO, ONE = (0, 0), (1, 0)
OMEGA = ((1, 0), (0, 1), (-1, -1))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, data):
    Path(path).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def add(x, y):
    return x[0] + y[0], x[1] + y[1]


def mul(x, y):
    a, b = x
    c, d = y
    return a*c - b*d, a*d + b*c - b*d


def atom_word(word):
    vec = [ONE]
    for atom in word:
        factor = (ONE, OMEGA[atom]) if atom < 3 else (ZERO, ONE)
        vec = [mul(x, y) for x in vec for y in factor]
    return vec


def fingerprint(words):
    """Exclude entire support families, modulo site and global phase symmetry."""
    m = len(words[0])
    best = None
    for perm in itertools.permutations(range(m)):
        for phase in range(3):
            key = tuple(sorted(tuple((w[i]+phase) % 3 if w[i] < 3 else 3 for i in perm) for w in words))
            if best is None or key < best:
                best = key
    return hashlib.sha256(repr((m, best)).encode()).hexdigest()


def make_corpus(seed, count_per_bucket, forbidden):
    rng = random.Random(seed)
    tasks = []
    for m in (3, 4, 5):
        dictionary = list(itertools.product(range(4), repeat=m))
        for k in (3, 5, 7):
            for index in range(count_per_bucket):
                while True:
                    words = sorted(rng.sample(dictionary, k))
                    fp = fingerprint(words)
                    if fp not in forbidden:
                        forbidden.add(fp)
                        break
                scale = PRIME if index % 10 == 0 else 1
                columns = [[(scale*a, scale*b) for a, b in atom_word(w)] for w in words]
                kind = ("in_span", "norrell", "omitted_row_perturbation", "cat")[index % 4]
                target = [ZERO] * (2**m)
                if kind in ("in_span", "omitted_row_perturbation"):
                    hidden = [(rng.randint(-2, 2), rng.randint(-2, 2)) for _ in words]
                    target = [tuple(sum(mul(c, v[i])[j] for c, v in zip(hidden, columns)) for j in (0, 1))
                              for i in range(2**m)]
                    if kind == "omitted_row_perturbation":
                        target[-1] = add(target[-1], (1, 1))
                elif kind == "norrell":
                    target[0] = ONE
                else:
                    target[0] = ONE
                    target[-1] = mul((rng.choice((-4, -1, 1, 4)), 0), rng.choice(OMEGA))
                tasks.append({"id": f"{seed}-{m}-{k}-{index}", "m": m, "k": k,
                              "support": words, "column_scale": scale, "target": target,
                              "family_fingerprint": fp, "evaluator_kind": kind})
    rng.shuffle(tasks)
    return tasks


def matrix(task):
    """Rebuild the complete rational system inside every timed policy task."""
    columns = [atom_word(w) for w in task["support"]]
    k, scale = task["k"], task["column_scale"]
    rows, rhs = [], []
    for i, t in enumerate(task["target"]):
        a = [scale*v[i][0] for v in columns]
        b = [scale*v[i][1] for v in columns]
        rows.append(list(map(F, a + [-x for x in b])))
        rows.append(list(map(F, b + [x-y for x, y in zip(a, b)])))
        rhs.extend(map(F, t))
    return rows, rhs


def mod_value(x, meter):
    meter["modular_operations"] += 2
    if x.denominator % PRIME == 0:
        raise ValueError("unlucky denominator")
    return (x.numerator % PRIME) * pow(x.denominator % PRIME, -1, PRIME) % PRIME


def modular_ranks(rows, rhs, meter):
    """Screen: forward row elimination of one augmented matrix."""
    n = len(rows[0])
    a = [[mod_value(x, meter) for x in row + [b]] for row, b in zip(rows, rhs)]
    rank = 0
    lhs = 0
    for j in range(n+1):
        pivot = next((i for i in range(rank, len(a)) if a[i][j]), None)
        if pivot is None:
            continue
        a[rank], a[pivot] = a[pivot], a[rank]
        inv = pow(a[rank][j], -1, PRIME)
        meter["modular_operations"] += 1
        for i in range(rank+1, len(a)):
            if a[i][j]:
                s = a[i][j] * inv % PRIME
                meter["modular_operations"] += 1
                for t in range(j, n+1):
                    a[i][t] = (a[i][t] - s*a[rank][t]) % PRIME
                    meter["modular_operations"] += 2
        rank += 1
        if j < n:
            lhs += 1
        if rank == len(a):
            break
    return lhs, rank


def independent_modular_ranks(rows, rhs, meter):
    """Checker: incremental column-span reduction, no screen pivots reused."""
    columns = [[mod_value(x, meter) for x in col] for col in zip(*rows)]
    columns.append([mod_value(x, meter) for x in rhs])
    basis = {}
    lhs = None
    for j, column in enumerate(columns):
        v = column[:]
        for p, q in sorted(basis.items()):
            if v[p]:
                s = v[p]
                for i in range(p, len(v)):
                    v[i] = (v[i] - s*q[i]) % PRIME
                    meter["modular_operations"] += 2
        pivot = next((i for i, x in enumerate(v) if x), None)
        if pivot is not None:
            inv = pow(v[pivot], -1, PRIME)
            meter["modular_operations"] += 1
            basis[pivot] = [(x*inv) % PRIME for x in v]
            meter["modular_operations"] += len(v)
        if j == len(columns)-2:
            lhs = len(basis)
    return lhs, len(basis)


def residual(rows, rhs, point, work):
    return [work.apply("sub", work.dot(row, point), b) for row, b in zip(rows, rhs)]


def check_certificate(rows, rhs, cert, work, meter):
    """Same full-system checker for every policy; no reduced-only acceptance."""
    started = time.process_time()
    before = work.operations
    if cert["kind"] == "point":
        ok = not any(residual(rows, rhs, cert["point"], work))
    elif cert["kind"] == "left":
        y = cert["left"]
        ok = (len(y) == len(rows) and
              all(work.dot(y, col) == 0 for col in zip(*rows)) and
              work.dot(y, rhs) != 0)
    elif cert["kind"] == "modular":
        lhs, aug = independent_modular_ranks(rows, rhs, meter)
        ok = lhs == len(rows[0]) and aug > lhs
    else:
        raise ValueError("unknown certificate")
    meter["audit_cpu_seconds"] += time.process_time()-started
    meter["audit_rational_operations"] += work.operations-before
    if not ok:
        raise AssertionError("certificate failed full independent check")


def exact(rows, rhs, selected, work, meter):
    # One shared Work object survives every projected attempt and fallback.
    meter["exact_solves"] += 1
    if len(selected) == len(rows):
        meter["full_solves"] += 1
    fac = ObservationFactor([rows[i] for i in selected], [rhs[i] for i in selected],
                            len(rows[0]), work)
    if fac.obstruction is None:
        return {"kind": "point", "point": fac.point}
    partial = fac.unit_dual(fac.obstruction)
    left = [F(0)]*len(rows)
    for i, value in zip(selected, partial):
        left[i] = value
    return {"kind": "left", "left": left}


def run_route(route, rows, rhs, work, meter):
    n, m = len(rows[0]), len(rows)
    if route == "modular":
        lhs, aug = modular_ranks(rows, rhs, meter)
        if lhs == n and aug > n:
            return {"kind": "modular", "prime": PRIME, "rank": lhs, "augmented_rank": aug}
        meter["modular_fallbacks"] += 1
    if route == "projected":
        selected = list(range(min(m, max(2, n//2))))
        for attempt in range(MAX_REFINEMENTS+1):
            cert = exact(rows, rhs, selected, work, meter)
            if cert["kind"] == "left":
                return cert
            errors = residual(rows, rhs, cert["point"], work)
            bad = [i for i, v in enumerate(errors) if v]
            if not bad:
                return cert
            meter["projection_failures"] += 1
            if attempt == MAX_REFINEMENTS or len(selected) == m:
                break
            selected = sorted(set(selected + bad[:max(2, n//2)]))
            meter["refinements"] += 1
        meter["projected_fallbacks"] += 1
    return exact(rows, rhs, list(range(m)), work, meter)


def bucket(task):
    return f"m{task['m']}_k{task['k']}"


def new_state():
    return {"ema": {}, "failure_streak": 0, "projection_locked": False,
            "anchor_certificates_since_lock": 0, "tasks": 0}


def choose(policy, key, costs, state):
    if policy == "anchor":
        return "full"
    if policy == "fixed_modular":
        return "modular"
    if policy == "fixed_projected":
        return "projected"
    scores = dict(costs[key])
    if policy.startswith("racr"):
        for route, value in state["ema"].items():
            scores[route] = value
        if state["projection_locked"]:
            scores.pop("projected", None)
    return min(scores, key=lambda route: (scores[route], ROUTES.index(route)))


def update(state, route, cpu, meter, disposition):
    old = state["ema"].get(route, cpu)
    state["ema"][route] = 0.75*old + 0.25*cpu
    state["tasks"] += 1
    if route == "projected":
        state["failure_streak"] = state["failure_streak"]+1 if meter["projection_failures"] else 0
        if state["failure_streak"] >= 2:
            state["projection_locked"] = True
            state["anchor_certificates_since_lock"] = 0
    elif state["projection_locked"] and meter["full_solves"] and disposition != "UNRESOLVED":
        state["anchor_certificates_since_lock"] += 1
        if state["anchor_certificates_since_lock"] >= 2:
            # A fresh trial is allowed; its own complete audit is still mandatory.
            state["projection_locked"] = False
            state["failure_streak"] = 0
            state["anchor_certificates_since_lock"] = 0


def run_one(task, policy, costs, states, log, max_work=MAX_WORK):
    wall0, cpu0 = time.perf_counter(), time.process_time()
    observer0 = time.process_time()
    key = bucket(task)  # No target type, feasibility label or future outcome observed.
    rows, rhs = matrix(task)
    observer_cpu = time.process_time()-observer0
    controller0 = time.process_time()
    state = new_state() if policy == "racr_no_memory" else states.setdefault(key, new_state())
    route = policy.removeprefix("route_") if policy.startswith("route_") else choose(policy, key, costs, state)
    controller_cpu = time.process_time()-controller0
    work = Work(max_work, MAX_BITS)
    meter = defaultdict(int)
    before_state = {k: v for k, v in state.items() if k != "ema"}
    route0 = time.process_time()
    cert = None
    try:
        cert = run_route(route, rows, rhs, work, meter)
        check_certificate(rows, rhs, cert, work, meter)
        disposition = "FEASIBLE" if cert["kind"] == "point" else "INFEASIBLE"
        limit = None
    except LimitReached as exc:
        disposition, limit = "UNRESOLVED", str(exc)
        cert = None
    route_cpu = time.process_time()-route0
    controller0 = time.process_time()
    if policy.startswith("racr"):
        update(state, route, route_cpu, meter, disposition)
    controller_cpu += time.process_time()-controller0
    out = {"id": task["id"], "family_fingerprint": task["family_fingerprint"], "bucket": key,
           "policy": policy, "route": route, "disposition": disposition, "limit": limit,
           "rational_operations": work.operations, "peak_rational_bits": work.peak_bits,
           "route_cpu_seconds": route_cpu, "observer_cpu_seconds": observer_cpu,
           "controller_cpu_seconds": controller_cpu, "metrics": dict(meter),
           "memory_before": before_state,
           "memory_after": {k: v for k, v in state.items() if k != "ema"},
           "certificate": cert}
    # Per-task certificate serialization and file write are inside the timer.
    log.write(json.dumps(out, default=str, sort_keys=True)+"\n")
    out["cpu_seconds"] = time.process_time()-cpu0
    out["wall_seconds"] = time.perf_counter()-wall0
    out.pop("certificate")
    return out


def controls():
    from io import StringIO
    # 1. A projected exact match does not imply a full match.
    rows = [[F(1), F(0)], [F(0), F(1)], [F(1), F(1)]]
    rhs = [F(1), F(1), F(3)]
    work, meter = Work(MAX_WORK, MAX_BITS), defaultdict(int)
    partial = exact(rows, rhs, [0, 1], work, meter)
    assert partial["point"] == [1, 1] and residual(rows, rhs, partial["point"], work) == [0, 0, -1]
    complete = run_route("projected", rows, rhs, work, meter)
    check_certificate(rows, rhs, complete, work, meter)
    assert complete["kind"] == "left"
    assert meter["projection_failures"] > 0 and meter["refinements"] > 0
    # 2. Rank-deficient modular images must escalate, even if augmented rank grows.
    rr, bb = [[F(PRIME)], [F(0)]], [F(1), F(0)]
    work2, meter2 = Work(MAX_WORK, MAX_BITS), defaultdict(int)
    assert modular_ranks(rr, bb, meter2) == (0, 1)
    cc = run_route("modular", rr, bb, work2, meter2)
    check_certificate(rr, bb, cc, work2, meter2)
    assert cc["kind"] == "point" and cc["point"] == [F(1, PRIME)]
    # 3. Budget exhaustion is unresolved, not infeasibility.
    task = {"id": "budget-control", "m": 2, "k": 1, "support": [(0, 1)],
            "column_scale": 1, "target": [ONE, ZERO, ZERO, ONE], "family_fingerprint": "control"}
    capped = run_one(task, "anchor", {}, {}, StringIO(), max_work=1)
    assert capped["disposition"] == "UNRESOLVED"
    # 4. Native phase update: the one-coordinate projection fails to commute.
    phase = [[0, -1], [1, -1]]
    pi, reduced = [[1, 0]], [[0]]
    commutation = [[sum(pi[i][k]*phase[k][j] for k in range(2)) -
                    sum(reduced[i][k]*pi[k][j] for k in range(1)) for j in range(2)] for i in range(1)]
    assert commutation == [[0, -1]]
    full_pi = [[1, 0], [0, 1]]
    restored = [[sum(full_pi[i][k]*phase[k][j] for k in range(2)) -
                 sum(phase[i][k]*full_pi[k][j] for k in range(2)) for j in range(2)] for i in range(2)]
    assert restored == [[0, 0], [0, 0]]
    # 5. A cross-task lock controls proposals, not the truth of a new identity.
    memory = new_state()
    failed = defaultdict(int, projection_failures=1)
    update(memory, "projected", 1.0, failed, "INFEASIBLE")
    update(memory, "projected", 1.0, failed, "INFEASIBLE")
    assert memory["projection_locked"]
    anchored = defaultdict(int, full_solves=1)
    update(memory, "full", 1.0, anchored, "FEASIBLE")
    assert memory["projection_locked"]
    update(memory, "full", 1.0, anchored, "FEASIBLE")
    assert not memory["projection_locked"]
    return {"projected_false_match_rejected": True, "modular_rank_loss_escalated": True,
            "budget_exhaustion_unresolved": True, "phase_commutation_residual": commutation,
            "full_coordinate_phase_projection_residual": restored,
            "projection_refinement_actually_exercised": True,
            "memory_locks_then_allows_audited_fresh_trial": True,
            "rational_operations": work.operations+work2.operations+capped["rational_operations"]}


def prepare():
    HERE.mkdir(parents=True, exist_ok=True)
    if (HERE / "freeze.json").exists():
        verify_freeze()
        return
    forbidden = set()
    calibration = make_corpus(2026121401, 10, forbidden)
    evaluation = make_corpus(2026121402, 20, forbidden)
    save(HERE/"calibration.json", calibration)
    save(HERE/"evaluation.json", evaluation)
    save(HERE/"controls.json", controls())
    freeze = {"schema": 1, "engine_sha256": EXPECTED, "source_sha256": sha(__file__),
              "protocol_sha256": sha(HERE/"PROTOCOL.md"),
              "implementation_sha256": sha(HERE/"IMPLEMENTATION.md"),
              "calibration_sha256": sha(HERE/"calibration.json"),
              "evaluation_sha256": sha(HERE/"evaluation.json"),
              "calibration_tasks": len(calibration), "evaluation_tasks": len(evaluation),
              "all_support_families_distinct": len(forbidden) == len(calibration)+len(evaluation),
              "repetitions": 3, "permutation_seeds": [2026121410+i for i in range(3)],
              "per_task_rational_cap": MAX_WORK, "max_bits": MAX_BITS,
              "shared_cpu_budgets_seconds": BUDGETS,
              "feature_buckets": "(site count, support size) only",
              "controller": {"ema_new_weight": 0.25, "lock_after_consecutive_failed_projected_tasks": 2,
                             "unlock_after_verified_full_anchor_tasks": 2},
              "target_truth_not_available_to_policies": True}
    save(HERE/"freeze.json", freeze)
    print(json.dumps({"prepared": freeze}), flush=True)


def verify_freeze():
    f = json.loads((HERE/"freeze.json").read_text())
    assert f["source_sha256"] == sha(__file__), "benchmark source changed after freezing"
    assert f["protocol_sha256"] == sha(HERE/"PROTOCOL.md")
    assert f["implementation_sha256"] == sha(HERE/"IMPLEMENTATION.md")
    for key in ("calibration", "evaluation"):
        assert f[key+"_sha256"] == sha(HERE/(key+".json"))
    return f


def calibrate():
    verify_freeze()
    tasks = json.loads((HERE/"calibration.json").read_text())
    wall0, cpu0 = time.perf_counter(), time.process_time()
    results = []
    with (HERE/"calibration_trace.jsonl").open("w") as log:
        for i, task in enumerate(tasks):
            rotated = ROUTES[i % 3:] + ROUTES[:i % 3]
            for route in rotated:
                results.append(run_one(task, "route_"+route, {}, {}, log))
    times = defaultdict(lambda: defaultdict(list))
    for r in results:
        times[r["bucket"]][r["route"]].append(r["route_cpu_seconds"])
    costs = {key: {route: mean(ts) for route, ts in routes.items()} for key, routes in times.items()}
    for task in tasks:
        outcomes = {r["disposition"] for r in results if r["id"] == task["id"]}
        assert len(outcomes) == 1 and "UNRESOLVED" not in outcomes
    summary = {"costs": costs, "cpu_seconds": time.process_time()-cpu0,
               "wall_seconds": time.perf_counter()-wall0, "runs": len(results),
               "results": results, "source_sha256": sha(__file__)}
    save(HERE/"calibration_results.json", summary)
    print(json.dumps({"calibration_cpu": summary["cpu_seconds"], "costs": costs}), flush=True)


def budget_curve(records, total_cpu):
    # Attribute fixed loop overhead evenly; full-pass time is charged exactly.
    extra = max(0.0, total_cpu-sum(r["cpu_seconds"] for r in records))/len(records)
    curve = []
    for budget in BUDGETS:
        elapsed, certified, attempted, overshoot, unresolved = 0.0, 0, 0, 0.0, 0
        for r in records:
            if elapsed >= budget:
                break
            elapsed += r["cpu_seconds"]+extra
            attempted += 1
            if elapsed <= budget:
                certified += r["disposition"] != "UNRESOLVED"
                unresolved += r["disposition"] == "UNRESOLVED"
            else:
                overshoot = elapsed-budget
                # The final nonpreemptible task is charged but not credited.
        curve.append({"budget_cpu_seconds": budget, "completed_before_budget": certified,
                      "unresolved_before_budget": unresolved, "attempted": attempted,
                      "charged_cpu_seconds": elapsed, "nonpreemptible_overshoot_seconds": overshoot})
    return curve


def evaluate():
    frozen = verify_freeze()
    calibration = json.loads((HERE/"calibration_results.json").read_text())
    assert calibration["source_sha256"] == frozen["source_sha256"]
    costs = calibration["costs"]
    tasks = json.loads((HERE/"evaluation.json").read_text())
    repetitions = []
    truth = {}
    for repetition, seed in enumerate(frozen["permutation_seeds"]):
        order = tasks[:]
        random.Random(seed).shuffle(order)
        policies = POLICIES[repetition:] + POLICIES[:repetition]
        arms = []
        for policy in policies:
            states, records = {}, []
            wall0, cpu0 = time.perf_counter(), time.process_time()
            with (HERE/f"trace_r{repetition}_{policy}.jsonl").open("w") as log:
                for task in order:
                    result = run_one(task, policy, costs, states, log)
                    records.append(result)
                    if result["disposition"] != "UNRESOLVED":
                        if task["id"] in truth:
                            assert truth[task["id"]] == result["disposition"]
                        else:
                            truth[task["id"]] = result["disposition"]
            cpu, wall = time.process_time()-cpu0, time.perf_counter()-wall0
            counts = dict(Counter(r["disposition"] for r in records))
            metrics = {key: sum(r["metrics"].get(key, 0) for r in records) for key in
                       ("exact_solves", "full_solves", "projection_failures", "refinements",
                        "modular_operations", "modular_fallbacks", "projected_fallbacks",
                        "audit_cpu_seconds", "audit_rational_operations")}
            arm = {"policy": policy, "cpu_seconds": cpu, "wall_seconds": wall,
                   "cold_start_cpu_seconds": cpu+(calibration["cpu_seconds"] if policy in
                                                ("greedy", "racr", "racr_no_memory") else 0),
                   "outcomes": counts, "routes": dict(Counter(r["route"] for r in records)),
                   "rational_operations": sum(r["rational_operations"] for r in records),
                   "observer_cpu_seconds": sum(r["observer_cpu_seconds"] for r in records),
                   "controller_cpu_seconds": sum(r["controller_cpu_seconds"] for r in records),
                   "metrics": metrics, "budget_curve": budget_curve(records, cpu), "records": records}
            arms.append(arm)
            print(json.dumps({"repetition": repetition, "policy": policy, "cpu": cpu,
                              "outcomes": counts, "routes": arm["routes"]}), flush=True)
        repetitions.append({"repetition": repetition, "permutation_seed": seed, "arms": arms})
        save(HERE/"evaluation_checkpoint.json", repetitions)
    aggregate = {}
    for policy in POLICIES:
        arms = [next(a for a in r["arms"] if a["policy"] == policy) for r in repetitions]
        aggregate[policy] = {"median_cpu_seconds": median(a["cpu_seconds"] for a in arms),
                             "cpu_seconds_all": [a["cpu_seconds"] for a in arms],
                             "median_wall_seconds": median(a["wall_seconds"] for a in arms),
                             "median_cold_start_cpu_seconds": median(a["cold_start_cpu_seconds"] for a in arms),
                             "rational_operations_all": [a["rational_operations"] for a in arms],
                             "routes_all": [a["routes"] for a in arms],
                             "outcomes_all": [a["outcomes"] for a in arms]}
    save(HERE/"evaluation_results.json", {"freeze": frozen, "calibration_cpu_seconds": calibration["cpu_seconds"],
                                         "aggregate": aggregate, "repetitions": repetitions,
                                         "truth_labels_after_comparison": truth,
                                         "all_certified_dispositions_agree": True})
    print(json.dumps({"aggregate": aggregate}), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("prepare", "calibrate", "evaluate", "all", "controls"))
    stage = parser.parse_args().stage
    if stage == "controls":
        print(json.dumps(controls(), indent=2))
    if stage in ("prepare", "all"):
        prepare()
    if stage in ("calibrate", "all"):
        calibrate()
    if stage in ("evaluate", "all"):
        evaluate()


if __name__ == "__main__":
    main()
