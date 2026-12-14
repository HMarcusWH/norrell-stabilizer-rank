"""Search repeated ternary cat-block constructions with exact term counting."""
from itertools import product
from math import comb,log
from pathlib import Path
import json
OUT=Path(__file__).resolve().parent
# Every library block supplies A^m + omega^k * scalar * B^m at uniform rank cost.
# 1->1, 3->3, 5->9 follow ternary phase averaging. 4->7 follows a separate identity.
# m divisible by3 requires direct phase placement, so only 3 supplied directly.
BLOCKS=[(1,1),(3,3),(5,9),(4,7),(7,27),(2,2)]
def count(spec):
 poly=[1];n=0;m=0
 for (size,cost),num in zip(BLOCKS,spec):
  m+=size*num;n+=num
  for _ in range(num):
   nxt=[0]*(len(poly)+1)
   for i,x in enumerate(poly):nxt[i]+=cost*x;nxt[i+1]+=x
   poly=nxt
 return m,3*poly[0]+sum(poly[3:])
def main():
 best=[];total=0;by_m={}
 for spec in product(range(7),range(24),range(12),range(4),range(6),range(5)):
  m,r=count(spec)
  if m==0 or m>100:continue
  total+=1;g=log(r,3)/m
  if m not in by_m or r<by_m[m]["rank_bound"]:by_m[m]={"counts":spec,"m":m,"rank_bound":r}
  if g<.405:best.append({'counts':spec,'m':m,'rank_bound':r,'gamma':g})
 best.sort(key=lambda z:z['gamma'])
 out={'scope':'one-dimensional phase averaging with mixed certified twisted blocks','blocks':BLOCKS,'best_by_copies':by_m,'candidate_count':total,'max_copies':100,'best':best[0],'top':best[:30]}
 (OUT/'nested_block_results.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps({k:v for k,v in out.items() if k not in ["best_by_copies","top"]},indent=2))
if __name__=='__main__':main()
