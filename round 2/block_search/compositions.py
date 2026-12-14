"""Fixed-domain primitive ablation and exact tensor closure.

Every proposal has <=32 triples, <=4 pairs, <=6 singletons, and at most one
extra block from the listed sizes, with total size <=100. Old and inherited
catalogues use identical proposal tuples. Entries absent from the old small
catalogue have the valid fallback A^m witness plus one pure-B term.
"""
from inherited_blocks import *
from macro_fibers import c
from itertools import product
from math import log
import csv,heapq

EXTRAS=[0,4,5,7,8,10,11,13,16,17,19,20,23]
OLD_COST={0:None,4:7,5:9,7:27,8:37,10:93,11:140,13:324,16:1212,17:2047,19:4791,20:7672,23:27839}
NEW_COST={0:None,4:6,5:9,7:25,8:35,10:91,11:138,13:322,16:1210,17:2045,19:4789,20:7670,23:27837}

def tail(costs):
    q=[1,0,0];total=1
    for v in costs:
        q=[q[0]*v,q[1]*v+q[0],q[2]*v+q[1]];total*=v+1
    return total-sum(q)

def count(costs,refine):
    rank=3*math.prod(costs)+tail(costs)
    saving=0
    if refine and 1 in costs and len(costs)>=2:
        outside=list(costs);outside.remove(1);outside.remove(min(outside))
        saving=tail(outside);rank-=saving
    return rank,saving

def proposals():
    for extra,t,p,s in product(EXTRAS,range(33),range(5),range(7)):
        m=extra+3*t+2*p+s
        if 1<=m<=100:yield (extra,t,p,s,m)

def search(catalogue,refine,without=None):
    out={};tested=0
    for extra,t,p,s,m in proposals():
        costs=[3]*t+[2]*p+[1]*s
        if extra:costs.append(OLD_COST[extra] if extra==without else catalogue[extra])
        r,saving=count(costs,refine);tested+=1
        row={'copies':m,'rank_bound':r,'extra':extra,'triples':t,'pairs':p,'singletons':s,'fiber_saving':saving,
             'primitive_costs':costs,'block_sizes':[3]*t+[2]*p+[1]*s+([extra] if extra else [])}
        if m not in out or r<out[m]['rank_bound']:out[m]=row
    return out,tested

def closure(base,candidates,max_m=1000):
    blocks=dict(base)
    for m,row in candidates.items():
        if row['rank_bound']<blocks.get(m,{'rank_bound':float('inf')})['rank_bound']:
            blocks[m]=row
    best=[1];parts=[[]]
    for m in range(1,max_m+1):
        r,k=min((best[m-k]*row['rank_bound'],k) for k,row in blocks.items() if k<=m)
        best.append(r);parts.append(parts[m-k]+[k])
    return blocks,best,parts

def residual_certificate(blocks,best):
    period=21;growth=10552
    weights={m:F(row['rank_bound']**period,growth**m) for m,row in blocks.items()}
    assert weights[21]==1 and all(v>=1 for v in weights.values())
    dist=[None]*period;paths=[None]*period;dist[0]=F(1);paths[0]=[]
    heap=[(F(1),0)]
    while heap:
        val,r=heapq.heappop(heap)
        if val!=dist[r]:continue
        for m,w in weights.items():
            rr=(r+m)%period;vv=val*w
            if dist[rr] is None or vv<dist[rr]:
                dist[rr]=vv;paths[rr]=paths[r]+[m];heapq.heappush(heap,(vv,rr))
    rows=[]
    for r in range(period):
        path=paths[r];seed_size=sum(path);seed_count=math.prod(blocks[m]['rank_bound'] for m in path)
        assert F(seed_count**period,growth**seed_size)==dist[r]
        assert all(dist[(r+m)%period]<=dist[r]*w for m,w in weights.items())
        rows.append({'residue':r,'seed_size':seed_size,'seed_count':seed_count,'blocks':path,
                     'potential_numerator':dist[r].numerator,'potential_denominator':dist[r].denominator})
    threshold=max(x['seed_size'] for x in rows)
    for m in range(threshold,len(best)):
        row=rows[m%period]
        assert best[m]==row['seed_count']*growth**((m-row['seed_size'])//period)
    return {'eventual_period':period,'eventual_growth':growth,'threshold':threshold,'residues':rows,
            'scope':'Optimality only within this finite tensor-generating set; exact rational residue potentials, not a stabilizer-rank lower bound.'}

def main():
    start=time.process_time()
    assert all(c(j)!=0 for j in range(3,46))
    baseline=json.loads((OLD/'norrell_work/composition/extended/tensor_envelope_results.json').read_text())
    base={row['size']:{'copies':row['size'],'rank_bound':row['count'],'source':'previous campaign'} for row in baseline['blocks']}
    _,prior,priorparts=closure(base,{})
    variants={};closures={}
    for name,catalogue,refine in [('old_catalogue',OLD_COST,False),('inherited_catalogue',NEW_COST,False),('old_plus_fiber',OLD_COST,True),('inherited_plus_fiber',NEW_COST,True)]:
        minima,n=search(catalogue,refine);blocks,best,parts=closure(base,minima)
        for m,row in minima.items():assert row['rank_bound']**21>=10552**m
        variants[name]={'proposal_count':n,'best_by_copies':minima,'improved_tensor_sizes_through_1000':[m for m in range(1,1001) if best[m]<prior[m]],
                        'best_exponent':min((log(row['rank_bound'],3)/m,m,row['rank_bound']) for m,row in blocks.items())}
        closures[name]=(blocks,best,parts)
    blocks,best,parts=closures['inherited_plus_fiber']
    raw_useful=[m for m in EXTRAS if m and OLD_COST[m]!=NEW_COST[m] and any(x['extra']==m and x['rank_bound']<variants['old_catalogue']['best_by_copies'][n]['rank_bound'] for n,x in variants['inherited_catalogue']['best_by_copies'].items())]
    refined_useful=[m for m in EXTRAS if m and OLD_COST[m]!=NEW_COST[m] and any(x['extra']==m and x['rank_bound']<variants['old_plus_fiber']['best_by_copies'][n]['rank_bound'] for n,x in variants['inherited_plus_fiber']['best_by_copies'].items())]
    ablations=[]
    for extra in sorted(set(raw_useful+refined_useful)):
        mins,n=search(NEW_COST,True,without=extra);_,bb,_=closure(base,mins)
        ablations.append({'removed_improvement_size':extra,'fallback_cost':OLD_COST[extra],'inherited_cost':NEW_COST[extra],
                          'proposal_count':n,'changed_tensor_sizes':[m for m in range(1,1001) if bb[m]>best[m]],
                          'changed_family_minima':[m for m,row in mins.items() if row['rank_bound']>variants['inherited_plus_fiber']['best_by_copies'][m]['rank_bound']]})
    cert=residual_certificate(blocks,best)
    finite=[{'copies':m,'previous':prior[m],'new':best[m],'composition':parts[m]} for m in range(1,101) if best[m]<prior[m]]
    active=[row for m,row in blocks.items() if row['rank_bound']<base[m]['rank_bound']]
    result={'scope':__doc__,'old_costs':OLD_COST,'inherited_costs':NEW_COST,'variants':variants,'primitive_removal_ablations':ablations,
            'useful_inherited_sizes_raw_domain':raw_useful,'useful_inherited_sizes_refined_domain':refined_useful,
            'finite_improvements_through_100':finite,'new_single_family_generators':active,'residue_certificate':cert,
            'uniform_remainder_bound':max(best[:21]),'cpu_seconds':time.process_time()-start,
            'note':'Counts are constructive upper bounds; coincident words may lower them further. Before/after comparison uses identical proposal tuples and exact arithmetic, not a statistical RACR efficacy experiment.'}
    (HERE/'composition_results.json').write_text(json.dumps(result,indent=2)+'\n')
    with (HERE/'tensor_envelope.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['m','previous_tensor_bound','tensor_bound','blocks'])
        w.writerows((m,prior[m],best[m],'+'.join(map(str,parts[m]))) for m in range(1001))
    print(json.dumps({k:v for k,v in result.items() if k not in ['variants','residue_certificate','finite_improvements_through_100','new_single_family_generators']},indent=2))
    print('FINITE',finite[:35]);print('ACTIVE',[(x['copies'],x['rank_bound'],x.get('block_sizes')) for x in active])
if __name__=='__main__':main()
