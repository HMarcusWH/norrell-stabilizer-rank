#!/usr/bin/env python3
"""Exact Norrell audit using unmodified Encabulator code; no stochastic search."""
from pathlib import Path
import argparse, importlib.util, hashlib, json, math, os, shutil, subprocess, sys
from fractions import Fraction
import sympy as sp
sys.dont_write_bytecode = True

PINNED_COMMIT='f8169b150b069919f16097961994059162c61d1e'
PINNED_SOURCE_HASHES={
    'companions/theorems/src/lib.rs':'7727f4f961763ddcaa496b85d3836d669220ec1ba6909a65a1112bf8e0959649',
    'research/theorems/formalize.py':'a646e3864a338151d98add03ecde777f84bb359a41cd97dcd27940c36209a803',
}

def load_module(name,path):
    spec=importlib.util.spec_from_file_location(name,path); mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def c(n): return -sum(math.comb(n,k)*(-1)**(n-k) for k in range(3,n+1,3))
def R(t,s):
    return 3**(t+1)+sum(math.comb(t,j)*math.comb(s,l)*3**j for j in range(t+1) for l in range(s+1) if t-j+s-l>=3)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def main():
    root=Path(__file__).resolve().parent
    ap=argparse.ArgumentParser()
    ap.add_argument('--repo',type=Path,default=Path(os.environ.get('ENCABULATOR_ROOT',str(root.parents[1]/'vendor/encabulator'))))
    ap.add_argument('--rustc',default=os.environ.get('RUSTC') or shutil.which('rustc'))
    ap.add_argument('--lean',default=os.environ.get('LEAN') or shutil.which('lean'))
    args=ap.parse_args()
    if not args.rustc or not args.lean:ap.error('Set RUSTC and LEAN, provide --rustc/--lean, or place both compilers on PATH.')
    if not (args.repo/'companions/theorems/src/lib.rs').is_file():ap.error('Set ENCABULATOR_ROOT or --repo to the pinned Encabulator source checkout.')
    out=root/'evidence';out.mkdir(exist_ok=True)
    models=[
      dict(name='inclusion_exclusion',A=[[-1,0,0,0],[0,-1,0,1],[0,1,-1,0],[0,0,1,-1]],c=[1,-1,0,0],x=[1,1,0,0],samples=[c(n) for n in range(32)]),
      dict(name='inclusion_exclusion_shifted',A=[[-1,0,0],[0,-2,-1],[0,1,-1]],c=[1,-1,0],x=[-1,-1,1],samples=[c(n+1) for n in range(32)]),
      dict(name='pure_triple_count',A=[[4,0,0,0],[0,3,0,0],[0,1,3,0],[0,0,1,3]],c=[1,2,-1,-1],x=[1,1,0,0],samples=[R(n,0) for n in range(32)]),
    ]
    lib=args.repo/'companions/theorems/src/lib.rs';emitter=args.repo/'research/theorems/formalize.py'
    source_hashes={str(p.relative_to(args.repo)):sha(p) for p in [lib,emitter]}
    assert source_hashes==PINNED_SOURCE_HASHES, 'Source hashes differ from the audited Encabulator version.'
    manifest={'encabulator_commit':PINNED_COMMIT,'source_sha256':source_hashes,'rustc_version':subprocess.check_output([args.rustc,'--version'],text=True).strip(),'lean_version':subprocess.check_output([args.lean,'--version'],text=True).strip()}
    subprocess.run([args.rustc,'--edition=2021','--crate-name','riemann_encabulator_theorems','--crate-type=rlib','-C','overflow-checks=yes',str(lib),'-o',str(out/'libriemann_encabulator_theorems.rlib')],check=True)
    subprocess.run([args.rustc,'--edition=2021','-C','overflow-checks=yes',str(root/'recurrence_runner.rs'),'--extern',f'riemann_encabulator_theorems={out / "libriemann_encabulator_theorems.rlib"}','-o',str(out/'recurrence_runner')],check=True)
    f=load_module('encabulator_formalize',emitter)
    lean_text='import Init\nset_option maxHeartbeats 4000000\nset_option linter.unusedSimpArgs false\nset_option linter.unusedVariables false\n'
    for mod in models:
        fixture=out/(mod['name']+'.txt')
        fixture.write_text('\n'.join([str(len(mod['A']))]+[','.join(map(str,row)) for row in mod['A']]+[','.join(map(str,mod[k])) for k in ['c','x','samples']])+'\n')
        res=subprocess.run([str(out/'recurrence_runner'),str(fixture)],capture_output=True,text=True,check=True)
        mod['encabulator']=json.loads(res.stdout)
        order=len(mod['encabulator']['taps'])-1
        mod['leading_hankel_determinant']=int(sp.Matrix([[mod['samples'][i+j] for j in range(order)] for i in range(order)]).det())
        assert mod['leading_hankel_determinant'] != 0
        # Independent direct link from closed combinatorial samples to transition model.
        state=mod['x'][:]
        for val in mod['samples']:
            assert sum(a*b for a,b in zip(mod['c'],state))==val
            state=[sum(a*b for a,b in zip(row,state)) for row in mod['A']]
        lean_text+=f.theorem(mod['name'],mod,mod['encabulator']['taps'])
    lean_text += (root/'coefficient_nonzero_tail.lean.txt').read_text()
    (out/'NorrellRecurrences.lean').write_text(lean_text)
    result=subprocess.run([args.lean,'-j1',str(out/'NorrellRecurrences.lean')],capture_output=True,text=True)
    (out/'lean.log').write_text(result.stdout+result.stderr)
    assert result.returncode==0, result.stdout+result.stderr
    assert 'sorryAx' not in result.stdout and 'Lean.ofReduceBool' not in result.stdout
    manifest['lean_returncode']=result.returncode
    # Evaluate exact two-parameter closed form on a broad finite grid (derivation in audit.md).
    for t in range(40):
        for s in range(40):
            q=(t+3*s)**2+5*t+9*s-36
            assert 18*R(t,s)==18*4**t*2**s-3**t*q
    # Finite part of analytic global-optimality certificate: all n=t+s<=8, m>=1.
    candidates=[]
    for n in range(1,9):
        for s in range(n+1):
            t=n-s;m=3*t+s;r=R(t,s)
            if (t,s)!=(7,0):assert 10552**m<r**21
            candidates.append(dict(t=t,s=s,m=m,R=r,is_minimum=(t,s)==(7,0),exact_comparison='R^21 - 10552^m',difference=r**21-10552**m))
    # Tail proof constants: B slightly exceeds the optimal per-copy base.
    B=Fraction(1554488,1000000)
    assert 10552<B**21
    assert B**3<4 and B**2>2
    assert R(8,0)>B**24
    assert Fraction((8**2+5*8-36)*3**8,18*4**8)<1
    # Symbolic monotonicity differences, represented in nonnegative shifted coordinates.
    # D(n,s)-8(n+2s+2) = 2+15k+k^2 +24s+4ks+4s^2 for n=9+k.
    # 4D(n,0)-3D(n+1,0) = 2+15k+k^2 for n=8+k.
    n,s,k=sp.symbols('n s k',integer=True,nonnegative=True)
    D=n*n+5*n-36+4*s*(n+s+1)
    s_difference=sp.expand((D-8*(n+2*s+2)).subs(n,9+k))
    n_difference=sp.expand((4*D.subs(s,0)-3*D.subs({n:n+1,s:0},simultaneous=True)).subs(n,8+k))
    assert s_difference==2+15*k+k*k+24*s+4*k*s+4*s*s
    assert n_difference==2+15*k+k*k
    manifest['tail_certificate']={'B':str(B),'s_monotonicity_difference':str(s_difference),'n_monotonicity_difference':str(n_difference),'finite_pairs':len(candidates),'strict_competitors':len(candidates)-1,'base_R_8_0':R(8,0)}
    # Nonvanishing certificate: (P-I)^3=3(P-P^2) for P^3=I; verify integer matrix identity.
    P=sp.Matrix([[0,0,1],[1,0,0],[0,1,0]]);T=P-sp.eye(3)
    assert T**3==3*(P-P**2)
    manifest['nonvanishing_certificate']={'T_cubed':(T**3).tolist(),'quotient':(P-P**2).tolist(),'conclusion':'c(n) == (-1)^n mod 3 for all n >= 3, hence c(n) != 0'}
    # Cross-check 1000 coefficient terms against direct binomial coefficients, including residues.
    coef=[c(n) for n in range(1000)]
    assert all(v%3==(-1)**n%3 for n,v in enumerate(coef) if n>=3)
    manifest['coefficient_residue_checks']=1000
    (out/'models_and_results.json').write_text(json.dumps(models,indent=2)+'\n')
    (out/'finite_optimality_certificate.json').write_text(json.dumps(candidates,indent=2)+'\n')
    (out/'audit_manifest.json').write_text(json.dumps(manifest,indent=2,default=int)+'\n')
    print(json.dumps({'models':[{'name':m['name'],**m['encabulator']} for m in models],'finite_pairs':len(candidates),'tail':'proved by explicit monotonicity','lean_returncode':result.returncode},indent=2))
if __name__=='__main__':main()
