"""Bounded weighted support search for unequal pairs of certified macro atoms."""
from exact import *
from macro_fibers import c
from itertools import product,combinations
from math import prod
import json,time

def main():
    start=time.process_time();out=[]
    for costs,ys in [((2,1),(-1,1)),((3,1),(1,1)),((3,2),(1,-1)),((2,2),(-1,-1))]:
        atoms=[[(ONE,scale(y,w)) for w in W]+[(ZERO,(F(y),F(0)))] for y in ys]
        words=list(product(range(4),repeat=2))
        vec=[tensor([atoms[i][a] for i,a in enumerate(w)]) for w in words]
        weights=[prod(1 if a==3 else costs[i] for i,a in enumerate(w)) for w in words]
        for u in range(2,6):
            v=[c(u),(c(u)+c(u+1))*ys[1],(c(u)+c(u+1))*ys[0],(c(u)+2*c(u+1)+c(u+2))*ys[0]*ys[1]]
            ref=(costs[0]*costs[1] if c(u) else 0)+(sum(costs) if c(u+1) else 0)+(1 if c(u+2) else 0)
            cand=sorted((sum(weights[j] for j in ids),ids) for n in range(1,5) for ids in combinations(range(16),n) if sum(weights[j] for j in ids)<ref)
            found=None;ops=0;tested=0
            for cost,ids in cand:
                co,k=solve([vec[j] for j in ids],[(F(x),F(0)) for x in v]);ops+=k;tested+=1
                if co is not None:
                    found={'cost':cost,'words':[words[j] for j in ids],'coefficients':serial(co)};break
            out.append({'costs':costs,'scalars':ys,'outside_B':u,'target':v,'reference':ref,'candidate_domain':len(cand),'tested':tested,'operations':ops,'new':found})
    here=Path(__file__).resolve().parent
    (here/'unequal_macro_results.json').write_text(json.dumps(out,indent=2)+'\n')
    receipt={'exact_support_checks':sum(x['tested'] for x in out),'encabulator_operations':sum(x['operations'] for x in out),
             'cpu_seconds':time.process_time()-start,'successful_cases':sum(x['new'] is not None for x in out),
             'scope':'Four explicitly listed unequal macro pairs, outside-B counts2..5, all supports of physical cost below incumbent in a16-column macro dictionary; stop at first improvement. Not all physical atom words.'}
    (here/'unequal_macro_receipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(receipt)
if __name__=='__main__':main()
