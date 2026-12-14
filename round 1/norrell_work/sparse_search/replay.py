#!/usr/bin/env python3
"""Replay the bounded exact research checks and regenerate receipts."""
from pathlib import Path
import argparse, subprocess, sys

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--quick', action='store_true', help='Skip the all-exact triple-support pass and the full local-fiber inventory.')
    args = p.parse_args()
    here = Path(__file__).resolve().parent
    tasks = [('verify_mixed_witnesses.py',), ('local_three.py',)]
    if not args.quick: tasks += [('local_three.py','--all-exact'), ('local_fibers.py',)]
    tasks += [('symmetric_orbits.py',), ('orbit_threshold.py',), ('verify_symmetric_certificate.py',)]
    for task in tasks:
        print('\nREPLAY', ' '.join(task), flush=True)
        subprocess.run([sys.executable,str(here/task[0]),*task[1:]],check=True)
    print('\nPASS: all requested exact checks completed.',flush=True)

if __name__ == '__main__': main()
