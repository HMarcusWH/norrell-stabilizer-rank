#!/usr/bin/env python3
"""Replay this package in an isolated copy, preserving the recorded artifacts."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import time
import zipfile

ROOT=Path(__file__).resolve().parent
REV='f8169b150b069919f16097961994059162c61d1e'


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--encabulator-root',type=Path,default=os.environ.get('ENCABULATOR_ROOT'))
    ap.add_argument('--lean',default=os.environ.get('LEAN','lean'))
    ap.add_argument('--rustc',default=os.environ.get('RUSTC','rustc'),help='Rust compiler for optional prior-campaign replay')
    ap.add_argument('--output',type=Path,default=ROOT/'replay_logs')
    ap.add_argument('--benchmark',action='store_true',help='Also obtain fresh timings with the frozen policies/corpora')
    ap.add_argument('--include-baseline',action='store_true',help='Also rerun the previous archive\'s nine-stage verification')
    args=ap.parse_args()
    if args.encabulator_root is None:
        ap.error('Supply --encabulator-root or ENCABULATOR_ROOT with the pinned checkout')
    engine=args.encabulator_root.resolve()
    lean=shutil.which(args.lean) or args.lean
    if not Path(lean).is_file():
        ap.error('A Lean 4 executable is required for the formal stages')
    deps=json.loads((ROOT/'SOURCE_DEPENDENCIES.json').read_text())
    for name,value in deps['encabulator_sources'].items():
        if sha(engine/name)!=value:
            raise RuntimeError(f'Pinned engine source differs: {name}')
    manifest=json.loads((ROOT/'MANIFEST.json').read_text())
    for entry in manifest['files']:
        path=ROOT/entry['path']
        if not path.is_file() or sha(path)!=entry['sha256']:
            raise RuntimeError(f'Package integrity mismatch: {entry["path"]}')
    args.output.mkdir(parents=True,exist_ok=True)
    summary={'engine_revision_expected':REV,'integrity_files_checked':len(manifest['files']),
             'stages':[],'benchmark_rerun_requested':args.benchmark,
             'baseline_rerun_requested':args.include_baseline}
    with tempfile.TemporaryDirectory(prefix='racr-round2-replay-') as name:
        tmp=Path(name)
        baseline_parent=tmp/'baseline';baseline_parent.mkdir()
        with zipfile.ZipFile(ROOT/'inputs/previous-campaign.zip') as archive:
            for member in archive.infolist():
                if not (baseline_parent/member.filename).resolve().is_relative_to(baseline_parent):
                    raise ValueError('Invalid path in baseline archive')
            archive.extractall(baseline_parent)
        baseline=baseline_parent/'norrell-encabulator-campaign-2026-12-14'
        work=tmp/'round2'
        shutil.copytree(ROOT,work,ignore=shutil.ignore_patterns('replay_logs','__pycache__'))
        env=dict(os.environ,ENCABULATOR_ROOT=str(engine),NORRELL_BASELINE=str(baseline),LEAN=str(lean),RUSTC=args.rustc)
        commands=[
            ('controller_controls',['controller/benchmark.py','controls']),
            ('projection_gate',['audit/projection_gate.py']),
            ('inherited_primitive_lean',['audit/audit_inherited_blocks.py']),
            ('fiber_identity_lean',['audit/emit_fiber_rewrite.py']),
            ('five_full_witnesses',['audit/audit_fiber_witnesses.py']),
            ('phase_minima_and_small_witnesses',['phase_search/audit_selected.py']),
            ('second_generation_inheritance',['phase_search/review_second_generation.py']),
            ('all_controller_certificates',['audit/audit_controller_certificates.py']),
            ('composition_envelopes_and_residues',['audit/audit_compositions.py']),
        ]
        if args.benchmark:
            commands.append(('fresh_frozen_benchmark',['controller/benchmark.py','all']))
        for title,argv in commands:
            start=time.perf_counter()
            with (args.output/(title+'.log')).open('w') as log:
                run=subprocess.run([sys.executable,*argv],cwd=work,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=300)
            row={'stage':title,'returncode':run.returncode,'wall_seconds':time.perf_counter()-start}
            summary['stages'].append(row)
            print(json.dumps(row),flush=True)
            if run.returncode:
                summary['passed']=False
                (args.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
                raise SystemExit(run.returncode)
        if args.include_baseline:
            start=time.perf_counter()
            command=[sys.executable,'run_verification.py']
            with (args.output/'previous_campaign.log').open('w') as log:
                run=subprocess.run(command,cwd=baseline,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=600)
            row={'stage':'previous_campaign','returncode':run.returncode,'wall_seconds':time.perf_counter()-start}
            summary['stages'].append(row)
            print(json.dumps(row),flush=True)
            if run.returncode:
                summary['passed']=False
                (args.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
                raise SystemExit(run.returncode)
        # Preserve replay receipts rather than overwrite any original measurement.
        receipts=args.output/'recomputed_receipts';receipts.mkdir(exist_ok=True)
        for relative in ['audit/controller_certificate_replay.json','audit/composition_audit.json',
                         'audit/fiber_witnesses/receipt.json','audit/fiber_rewrite/receipt.json',
                         'audit/inherited_blocks/receipt.json','audit/projection_gate/receipt.json',
                         'phase_search/selected_candidate_audit.json']:
            path=work/relative
            if path.exists():
                shutil.copy2(path,receipts/relative.replace('/','__'))
        if args.benchmark:
            shutil.copytree(work/'controller',args.output/'fresh_benchmark',dirs_exist_ok=True,
                            ignore=shutil.ignore_patterns('__pycache__'))
    summary['passed']=True
    (args.output/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({'passed':True,'stages':len(summary['stages']),'receipts':str(args.output)}),flush=True)


if __name__=='__main__':
    main()
