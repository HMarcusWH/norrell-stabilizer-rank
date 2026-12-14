#!/usr/bin/env python3
"""Replay certificates from a relocated campaign package."""
from pathlib import Path
import argparse
import json
import os
import subprocess
import sys
import time


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--python-only", action="store_true")
    args = parser.parse_args()
    root = Path(__file__).resolve().parent
    logs = root / "replay_logs"
    logs.mkdir(exist_ok=True)
    tasks = [
        ("original_verifier", ["inputs/norrell-product-stabilizer-rank-v1/verify/verify_norrell_product_family.py"]),
        ("mixed_witnesses", ["norrell_work/sparse_search/verify_mixed_witnesses.py"]),
        ("physical_orbits", ["norrell_work/composition/verify_mixed_orbits.py"]),
        ("phase_certificates", ["norrell_work/phase_search/rank2_certificate.py"]),
        ("symmetric_obstruction", ["norrell_work/sparse_search/verify_symmetric_certificate.py"]),
        ("baseline_tensor", ["norrell_work/composition/tensor_envelope.py", "--out", "norrell_work/composition/baseline"]),
        ("extended_tensor", ["norrell_work/composition/tensor_envelope.py", "--out", "norrell_work/composition/extended", "--witness-dir", "norrell_work/phase_search"]),
    ]
    if not args.python_only:
        tasks += [
            ("native_recurrences_and_lean", ["norrell_work/audit/run_audit.py"]),
            ("seven_copy_lean", ["norrell_work/audit/emit_m7_certificate.py"]),
        ]
    results = []
    for name, command in tasks:
        print("Verifying:", name, flush=True)
        started = time.monotonic()
        env = os.environ.copy()
        env["PYTHONDONTWRITEBYTECODE"] = "1"
        result = subprocess.run([sys.executable, *command], cwd=root, env=env,
                                text=True, capture_output=True)
        (logs / (name + ".log")).write_text(result.stdout + result.stderr)
        row = {"stage": name, "returncode": result.returncode,
               "seconds": time.monotonic() - started}
        results.append(row)
        (logs / "summary.json").write_text(json.dumps(results, indent=2) + "\n")
        if result.returncode:
            print("FAILED:", name, "See", logs / (name + ".log"), flush=True)
            raise SystemExit(result.returncode)
        print("Passed:", name, flush=True)
    print("All requested certificate checks passed.", flush=True)


if __name__ == "__main__":
    main()
