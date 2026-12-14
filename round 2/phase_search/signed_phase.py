#!/usr/bin/env python3
"""Bounded exact F3^2 projector search with both signs of every direction."""
from pathlib import Path
from itertools import product
from math import comb, log
from fractions import Fraction
import argparse, csv, hashlib, json, os, sys, time
import numpy as np

HERE=Path(__file__).resolve().parent
OLD=Path(os.environ.get("NORRELL_BASELINE",str(HERE.parents[1]/"deliverables/norrell-encabulator-campaign-2026-12-14")))
REPO=Path(os.environ.get("ENCABULATOR_ROOT","/workspace/scratch/cc7d9adfeafd/encabulator"))
COLS=((1,0),(2,0),(0,1),(0,2),(1,1),(2,2),(1,2),(2,1))
W=((1,0),(0,1),(-1,-1))
PIN="163c05ac8d31b93261c0d9a2c884bd989cb9e1061d59d590e65302efd8429399"

def emul(x,y):
 a,b=x;c,d=y
 return a*c-b*d,a*d+b*c-b*d

def engine_fourier_certificate(rank):
 """Certify a lossless rational Fourier representation and all shift actions."""
 source=REPO/"companions/discovery/discover.py"
 assert hashlib.sha256(source.read_bytes()).hexdigest()==PIN
 sys.path.insert(0,str(source.parent))
 from discover import Span,Work
 group=list(product(range(3),repeat=rank));dim=len(group)
 nonzero=[v for v in group if any(v)]
 reps=[v for v in nonzero if v<tuple((-x)%3 for x in v)]
 V=[[1]*dim]
 for z in reps:
  chars=[W[sum(x*y for x,y in zip(z,g))%3] for g in group]
  V.extend([[c[j] for c in chars] for j in [0,1]])
 work=Work(10000000,1024);span=Span(dim,work)
 for row in V:assert span.insert([Fraction(x) for x in row])
 assert len(span.basis)==dim
 index={g:i for i,g in enumerate(group)}
 residual_entries=0;wrong_residual_entries=0;wrong_max_residual=0
 for h in nonzero:
  Sh=[[0]*dim for _ in group]
  for j,g in enumerate(group):
   Sh[index[tuple((a+b)%3 for a,b in zip(g,h))]][j]=1
  for j,row in enumerate(V):
   actual=[work.dot([Fraction(x) for x in row],[Fraction(Sh[k][g]) for k in range(dim)]) for g in range(dim)]
   if j==0:expected=V[0]
   else:
    z=reps[(j-1)//2];a,b=W[sum(x*y for x,y in zip(z,h))%3]
    r0=1+2*((j-1)//2);r1=r0+1
    expected=[a*V[r0][g]-b*V[r1][g] if j%2 else b*V[r0][g]+(a-b)*V[r1][g] for g in range(dim)]
   assert actual==expected
   residual_entries+=dim
   # Deliberately use Gaussian multiplication for the same coordinates.
   # This changes the action of a+b*omega to [[a,-b],[b,a]].
   # Replay the actual observed shift against that corrupt prediction.
   if j:
    corrupt=[a*V[r0][g]-b*V[r1][g] if j%2 else b*V[r0][g]+a*V[r1][g] for g in range(dim)]
    errors=[abs(x-y) for x,y in zip(actual,corrupt)]
    wrong_residual_entries+=sum(bool(x) for x in errors)
    wrong_max_residual=max(wrong_max_residual,max(errors))
 assert wrong_residual_entries>0 and wrong_max_residual>0
 return {"rank":rank,"state_dimension":dim,"fourier_rank":len(span.basis),
         "shift_operators_checked":len(nonzero),"exact_commutation_residual_entries":residual_entries,
         "projection_residual":0,"wrong_field_control_rejected":True,
         "wrong_field_nonzero_residual_entries":wrong_residual_entries,
         "wrong_field_max_absolute_residual":str(wrong_max_residual),
         "trust_reset":"Gaussian-action prediction rejected by observed nonzero residual; correct Eisenstein predictions have zero residual on the same observations.",
         "encabulator_operations":work.operations,"engine_sha256":PIN}

def support_array(cap):
 """Compute every Möbius coefficient in a bounded eight-index cube exactly."""
 N=cap+1;shape=(N,)*8;S=np.zeros(shape,dtype=np.int64)
 powers=[]
 for e in range(3):
  p=[(1,0)];x=(W[e][0]-1,W[e][1])
  for _ in range(cap):p.append(emul(p[-1],x))
  powers.append(p)
 for z in product(range(3),repeat=2):
  es=[sum(a*b for a,b in zip(z,h))%3 for h in COLS]
  free=[i for i,e in enumerate(es) if e]
  if not free:S[(0,)*8]+=1;continue
  a=np.array(1,dtype=np.int64);b=np.array(0,dtype=np.int64)
  for i in free:
   c=np.array([p[0] for p in powers[es[i]]],dtype=np.int64)
   d=np.array([p[1] for p in powers[es[i]]],dtype=np.int64)
   a,b=a[...,None]*c-b[...,None]*d,a[...,None]*d+b[...,None]*(c-d)
  sl=tuple(slice(None) if i in free else 0 for i in range(8))
  # z and -z conjugate, so imaginary pieces cancel in the full sum.
  S[sl]+=a
 assert not np.any(S%9)
 parity=np.ones(shape,dtype=np.int64)
 for axis in range(8):
  sh=[1]*8;sh[axis]=N
  parity*=np.array([(-1)**n for n in range(N)],dtype=np.int64).reshape(sh)
 c=parity-S//9
 assert c[(0,)*8]==0
 return c!=0

def transform(F,cap):
 N=cap+1
 B=np.array([[comb(n,k)*3**(n-k) if k<=n else 0 for k in range(N)] for n in range(N)],dtype=np.int64)
 R=F.astype(np.int64)
 for axis in range(8):
  R=np.moveaxis(np.tensordot(B,R,axes=(1,axis)),0,axis)
 return R

def diff(R,axis,offset):
 lo=[slice(None)]*8;hi=lo.copy();lo[axis]=slice(None,-1);hi[axis]=slice(1,None)
 return R[tuple(hi)]-offset*R[tuple(lo)]

def baseline():
 p=OLD/"norrell_work/composition/extended/tensor_envelope.csv"
 return {int(row["m"]):int(row["tensor_bound"]) for row in csv.DictReader(p.open())}

def decode(flat,N):
 return tuple(map(int,np.unravel_index(int(flat),(N,)*8)))

def search(cap=5,max_triples=24,pairs=False,singles=False):
 start=time.process_time();wall=time.monotonic();N=cap+1
 added=int(pairs)+int(singles);F=support_array(cap+added);R=transform(F,cap+added);del F
 T=np.zeros((N,)*8,dtype=np.int64);directions=np.zeros_like(T)
 axes=[]
 for axis in range(8):
  sh=[1]*8;sh[axis]=N;a=np.arange(N,dtype=np.int64).reshape(sh);axes.append(a);T+=a
 for i in range(0,8,2):directions+=(axes[i]+axes[i+1]>0)
 original=baseline();minimum={};count=0;improvements=[];trace=[]
 pair_options=list(range(8))+[None] if pairs else [None]
 single_options=list(range(8))+[None] if singles else [None]
 for paxis in pair_options:
  Rp=diff(R,paxis,1) if paxis is not None else R
  for saxis in single_options:
   Rs=diff(Rp,saxis,2) if saxis is not None else Rp
   extraP=int(paxis is not None);extraS=int(saxis is not None)
   correction=Rs[(slice(0,N),)*8]
   outer=np.array([3**(i+2)*2**extraP for i in range(max_triples+1)],dtype=np.int64)
   valid=(T>=1)&(T<=max_triples)
   dirs=np.zeros_like(T)
   for i in range(0,8,2):
    dirs+=(axes[i]+axes[i+1]+int(paxis in [i,i+1])+int(saxis in [i,i+1])>0)
   valid &= dirs>=2
   count+=int(valid.sum())
   # These entries depend only on indices of total <=max_triples+added.
   # 4^(total)+3^(total+2) <2^63 certifies all relevant transform arithmetic.
   assert max_triples+added<=30
   assert 4**(max_triples+added)+3**(max_triples+added+2)<2**63
   for t in range(1,max_triples+1):
    idxs=np.flatnonzero((valid&(T==t)).ravel())
    if not len(idxs):continue
    vals=correction.ravel()[idxs]+outer[t]
    j=int(np.argmin(vals));rank=int(vals[j]);counts=decode(idxs[j],N)
    m=3*t+2*extraP+extraS
    item={"triples":counts,"pair_direction":paxis,"single_direction":saxis,
          "copies":m,"rank_bound":rank,"columns":COLS}
    if m not in minimum or rank<minimum[m]["rank_bound"]:
     minimum[m]=item
   trace.append({"stage":"exact_count_batch","pair_direction":paxis,"single_direction":saxis,
                 "valid_candidates":int(valid.sum()),"trust_domain_total_index":max_triples+added,
                 "status":"exact admitted-domain arithmetic"})
 for m,row in minimum.items():
  row["beats_asymptotic"]=row["rank_bound"]**21<10552**m
  row["baseline"]=original[m]
  row["improves_finite"]=row["rank_bound"]<original[m]
  if row["improves_finite"]:improvements.append(row)
 out={"scope":"All eight nonzero F3^2 directions including both signs; bounded multiplicities; generic counts before possible cross-term deduplication",
      "cap_triples_per_oriented_direction":cap,"max_triples":max_triples,"max_pairs":int(pairs),
      "max_singles":int(singles),"candidate_count":count,"best_by_copies":minimum,
      "finite_improvements":improvements,"cpu_seconds":time.process_time()-start,
      "wall_seconds":time.monotonic()-wall,"trace":trace,
      "integer_safety":"All selected values depend on total indices <=30; all transform contributions and finite-difference operands fit int64 on that domain. Higher-index overflow cannot enter lower-index output due to triangularity."}
 return out

def main():
 ap=argparse.ArgumentParser();ap.add_argument("--mixed",action="store_true");args=ap.parse_args()
 proofs=[engine_fourier_certificate(r) for r in [2,3]]
 (HERE/"fourier_intertwining_certificate.json").write_text(json.dumps(proofs,indent=2)+"\n")
 result=search(cap=3,max_triples=18,pairs=True,singles=True) if args.mixed else search()
 name="signed_rank2_mixed_results.json" if args.mixed else "signed_rank2_results.json"
 (HERE/name).write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({k:v for k,v in result.items() if k not in ["trace","best_by_copies"]},indent=2),flush=True)

if __name__=="__main__":main()
