"""Complete weighted two-macro-block support search with actual Encabulator."""
from exact import *
from itertools import product,combinations
from math import comb,prod
import time,json

def c(n):return -sum(comb(n,k)*(-1)**(n-k) for k in range(3,n+1,3))
def main():
 start=time.process_time();out=Path(__file__).resolve().parent
 atoms=[(ONE,w) for w in W]+[(ZERO,ONE)]
 words=list(product(range(4),repeat=2))
 vectors=[tensor([atoms[j] for j in word]) for word in words]
 weights=[prod(1 if j==3 else 3 for j in word) for word in words]
 results=[];total_ops=0
 for u in range(2,6):
  v=[c(u),c(u)+c(u+1),c(u)+c(u+1),c(u)+2*c(u+1)+c(u+2)]
  target=[(F(x),F(0)) for x in v]
  reference=7 if u==2 else 16
  tested=0;best=None;negative=0
  candidates=[]
  for count in range(1,5):
   for ids in combinations(range(16),count):
    cost=sum(weights[j] for j in ids)
    if cost<reference:candidates.append((cost,ids))
  candidates.sort()
  for cost,ids in candidates:
   co,ops=solve([vectors[j] for j in ids],target);total_ops+=ops;tested+=1
   if co is not None:
    best={"cost":cost,"words":[words[j] for j in ids],"coefficients":serial(co)};break
   negative+=1
  results.append({"outside_B_blocks":u,"target_A3_B3_coordinates":v,"reference_cost":reference,
                  "supports_checked":tested,"lower_cost_support_domain":len(candidates),"new_representation":best,
                  "all_rejections_have_exact_left_certificates":negative==tested})
  print(results[-1],flush=True)
 data={"scope":"Every support of weighted cost below the reference in {Z3(0),Z3(1),Z3(2),B3}^2. Supports of size<=4 suffice because the macro tensor space has dimension4 over Q(omega); dependent supports can lose a term without increasing positive cost. This is not exhaustive over all4^6 physical atoms.","results":results,"encabulator_operations":total_ops,"cpu_seconds":time.process_time()-start,
       "route":[{"action":"observe","decision":"Prior <=3-coordinate obstruction does not cover two triple blocks"},{"action":"project","basis":"A3,B3 on each of two macro blocks","validity":"Every macro atom has a separately proven physical three-site decomposition"},{"action":"exact_support_search","decision":"Exhaust weighted supports below each incumbent"},{"action":"retain","disposition":"exact restricted obstruction if every support rejected"}]}
 (out/"macro_fiber_results.json").write_text(json.dumps(data,indent=2)+"\n")
 print(json.dumps({k:v for k,v in data.items() if k!="results"},indent=2))
if __name__=="__main__":main()
