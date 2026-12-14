#!/usr/bin/env python3
"""Bounded rank-three F3 character projectors with five column types."""
from itertools import product,combinations
from math import comb,log
from pathlib import Path
import json,time
import numpy as np
from signed_phase import W,emul,baseline,HERE

def support(cols,cap):
 d=len(cols);N=cap+1;rank=len(cols[0]);shape=(N,)*d
 S=np.zeros(shape,dtype=np.int64)
 powers=[]
 for e in range(3):
  p=[(1,0)];x=(W[e][0]-1,W[e][1])
  for _ in range(cap):p.append(emul(p[-1],x))
  powers.append(p)
 for z in product(range(3),repeat=rank):
  es=[sum(a*b for a,b in zip(z,h))%3 for h in cols]
  free=[i for i,e in enumerate(es) if e]
  if not free:S[(0,)*d]+=1;continue
  a=np.array(1,dtype=np.int64);b=np.array(0,dtype=np.int64)
  for i in free:
   c=np.array([p[0] for p in powers[es[i]]],dtype=np.int64)
   dd=np.array([p[1] for p in powers[es[i]]],dtype=np.int64)
   a,b=a[...,None]*c-b[...,None]*dd,a[...,None]*dd+b[...,None]*(c-dd)
  S[tuple(slice(None) if i in free else 0 for i in range(d))]+=a
 assert not np.any(S%(3**rank))
 parity=np.ones(shape,dtype=np.int64)
 for axis in range(d):
  sh=[1]*d;sh[axis]=N
  parity*=np.array([(-1)**n for n in range(N)],dtype=np.int64).reshape(sh)
 coeff=parity-S//(3**rank)
 assert coeff[(0,)*d]==0
 return coeff!=0

def transform(F,cap):
 N=cap+1;d=F.ndim
 B=np.array([[comb(n,k)*3**(n-k) if k<=n else 0 for k in range(N)] for n in range(N)],dtype=np.int64)
 R=F.astype(np.int64)
 for axis in range(d):R=np.moveaxis(np.tensordot(B,R,axes=(1,axis)),0,axis)
 return R

def main(cap=8,max_blocks=30):
 start=time.process_time();wall=time.monotonic()
 base=((1,0,0),(0,1,0),(0,0,1))
 forbidden=set(base)|{tuple((-x)%3 for x in h) for h in base}|{(0,0,0)}
 extras=[h for h in product(range(3),repeat=3) if h not in forbidden]
 original=baseline();minimum={};trace=[];total=0
 N=cap+1;shape=(N,)*5;T=np.zeros(shape,dtype=np.int64);valid=np.ones(shape,dtype=bool)
 for axis in range(5):
  sh=[1]*5;sh[axis]=N;a=np.arange(N,dtype=np.int64).reshape(sh)
  T+=a
  if axis<3:valid &= a>0
 valid &= T<=max_blocks
 masks={n:np.flatnonzero((valid&(T==n)).ravel()) for n in range(3,max_blocks+1)}
 for h,g in combinations(extras,2):
  cols=base+(h,g);F=support(cols,cap);R=transform(F,cap)
  local=[]
  for n,idxs in masks.items():
   if not len(idxs):continue
   vals=R.ravel()[idxs]+3**(n+3);j=int(np.argmin(vals));rank=int(vals[j])
   counts=tuple(map(int,np.unravel_index(int(idxs[j]),shape)))
   m=3*n;item={"columns":cols,"counts":counts,"copies":m,"rank_bound":rank}
   if m not in minimum or rank<minimum[m]["rank_bound"]:minimum[m]=item
   local.append(item)
  total+=int(valid.sum())
  best=min(local,key=lambda x:log(x["rank_bound"])/x["copies"])
  trace.append({"stage":"exact_rank3_count_batch","columns":cols,"configurations":int(valid.sum()),"best":best})
 improvements=[]
 for m,row in minimum.items():
  row["baseline"]=original[m];row["improves_finite"]=row["rank_bound"]<original[m]
  row["beats_asymptotic"]=row["rank_bound"]**21<10552**m
  if row["improves_finite"]:improvements.append(row)
 out={"scope":"F3^3 projectors with mandatory independent basis columns and two additional distinct nonbasis vectors from20 choices; each type has0..8 triple blocks, mandatory basis types1..8; total<=30",
      "column_patterns":len(trace),"candidate_count":total,"cap_per_type":cap,"max_blocks":max_blocks,
      "best_by_copies":minimum,"finite_improvements":improvements,"trace":trace,
      "cpu_seconds":time.process_time()-start,"wall_seconds":time.monotonic()-wall,
      "integer_safety":"At most5*8 coefficient powers, magnitude controlled by27*3^20<2^63. Selected transform outputs depend on total<=30 so4^30+3^33<2^63."}
 (HERE/"rank3_results.json").write_text(json.dumps(out,indent=2)+"\n")
 print(json.dumps({k:v for k,v in out.items() if k not in ["trace","best_by_copies"]},indent=2),flush=True)

if __name__=="__main__":main()
