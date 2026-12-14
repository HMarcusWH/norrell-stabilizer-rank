"""Exact rank-two ternary phase-projector support search for Norrell blocks.
A new research adapter: finite arithmetic independent of kernel certification.
"""
from itertools import product
from math import comb,log
from pathlib import Path
import json, time
import numpy as np
OUT=Path(__file__).resolve().parent

def mul(x,y):
 a,b=x;c,d=y
 return (a*c-b*d,a*d+b*c-b*d)
def add(x,y):return(x[0]+y[0],x[1]+y[1])
W=((1,0),(0,1),(-1,-1))
def phase_c(counts,cols,powers):
 u=sum(counts)
 if u==0:return 0
 total=(0,0)
 for z in product(range(3),repeat=2):
  p=(1,0)
  for n,h in zip(counts,cols):
   e=sum(a*b for a,b in zip(z,h))%3
   p=mul(p,powers[e][n])
  total=add(total,p)
 assert total[1]==0 and total[0]%9==0
 return (-1)**u-total[0]//9

def main(cap=10,mx=27):
 start=time.time();results=[];best=(1.,None)
 powers=[]
 for w in W:
  x=(w[0]-1,w[1]);p=[(1,0)]
  for i in range(cap):p.append(mul(p[-1],x))
  powers.append(p)
 B=np.array([[comb(n,r)*3**(n-r) if r<=n else 0 for r in range(cap+1)] for n in range(cap+1)],dtype=np.int64)
 # Fix first two independent directions; all four orientation assignments searched.
 patterns=[]
 for a,b in product([1,2],repeat=2):
  cols=[(1,0),(0,1),(a,a), (b,2*b%3)]
  F=np.zeros([cap+1]*4,dtype=np.int64)
  coeff={}
  for rs in product(range(cap+1),repeat=4):
   c=phase_c(rs,cols,powers);F[rs]=c!=0
  R=F
  for axis in range(4):
   R=np.moveaxis(np.tensordot(B,R,axes=(1,axis)),0,axis)
  local=[]
  for ns in product(range(cap+1),repeat=4):
   n=sum(ns)
   if not (1<=n<=mx) or sum(x>0 for x in ns)<2:continue
   rank=3**(n+2)+int(R[ns]); gamma=log(rank,3)/(3*n)
   entry={'columns':cols,'counts':ns,'copies':3*n,'rank_bound':rank,'gamma':gamma}
   local.append(entry)
   if gamma<best[0]:best=(gamma,entry)
  local.sort(key=lambda e:e['gamma']);results.extend(local[:15]);patterns.append({'columns':cols,'candidates':len(local),'best':local[0]})
  print('PATTERN',a,b,'best',local[0],flush=True)
 results.sort(key=lambda e:e['gamma'])
 out={'scope':'rank-2 ternary character projectors, four oriented projective directions, pure triple blocks','cap_per_direction':cap,'max_blocks':mx,'patterns':patterns,'best':best[1],'top':results[:30],'elapsed_seconds':time.time()-start,'candidate_count':sum(x['candidates'] for x in patterns)}
 (OUT/'rank2_phase_results.json').write_text(json.dumps(out,indent=2)+'\n')
 print(json.dumps({k:v for k,v in out.items() if k!='top'},indent=2))
if __name__=='__main__':main()
