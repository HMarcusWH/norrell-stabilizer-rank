"""Bounded six-coordinate refinement of the supplied compact33-copy witness.

Only nonempty outside-B masks; six symmetry-representative triple pairs.
Normalize macro targets, cache them, and solve all cheaper16-column supports.
The two-triple macro space has dimension4 over Q(omega), so supports<=4
suffice within this dictionary. The physical dictionary is not exhausted.
"""
from inherited_blocks import *
from itertools import product,combinations
from math import gcd,prod

def main():
    start=time.process_time()
    path=OLD/'norrell_work/phase_search/N-m33-rank2-upper-2383468-compact.json'
    d=json.loads(path.read_text());cs=dict(d['nonzero_corrections']);pairs=[(0,1),(0,4),(0,8),(4,5),(4,8),(8,9)]
    words=list(product(range(4),repeat=2));atoms=[(ONE,w) for w in W]+[(ZERO,ONE)]
    vec=[tensor([atoms[j] for j in word]) for word in words]
    weights=[prod(1 if j==3 else 3 for j in word) for word in words]
    supports={ref:sorted((sum(weights[j] for j in ids),ids) for n in range(1,5) for ids in combinations(range(16),n) if sum(weights[j] for j in ids)<ref) for ref in range(17)}
    cache={};results=[];ops=0;checks=0
    for i,j in pairs:
        rest=[k for k in range(11) if k not in [i,j]];changes=[];saving=0;classes=set()
        for mask in range(1,1<<len(rest)):
            T=sum(1<<rest[b] for b in range(len(rest)) if mask>>b&1)
            cc=[cs.get(T,0),cs.get(T|1<<j,0),cs.get(T|1<<i,0),cs.get(T|1<<i|1<<j,0)]
            ref=9*bool(cc[0])+3*(bool(cc[1])+bool(cc[2]))+bool(cc[3]);v=[cc[0],cc[0]+cc[1],cc[0]+cc[2],sum(cc)]
            if not any(v):continue
            divisor=gcd(*v)*(1 if next(x for x in v if x)>0 else -1)
            normalized=tuple(x//divisor for x in v);key=(ref,normalized);classes.add(key)
            if key not in cache:
                found=None;tested=0;operations=0
                for cost,ids in supports[ref]:
                    co,work=solve([vec[k] for k in ids],[(F(x),F(0)) for x in normalized]);operations+=work;tested+=1
                    if co is not None:
                        assert all(x!=ZERO for x in co)
                        found={'cost':cost,'words':[words[k] for k in ids],'coefficients':serial(co)};break
                cache[key]={'reference':ref,'normalized_target':normalized,'tested':tested,'domain':len(supports[ref]),'operations':operations,'new':found}
                ops+=operations;checks+=tested
            found=cache[key]['new']
            if found:
                multiplicity=3**(len(rest)-mask.bit_count())
                saving+=(ref-found['cost'])*multiplicity
                changes.append({'outside_mask':T,'target':v,'normalization_divisor':divisor,'old_cost':ref,'new_cost':found['cost'],'multiplicity':multiplicity,
                                'macro_words':found['words'],'normalized_coefficients':found['coefficients']})
        row={'inside_blocks':[i,j],'normalized_target_classes':len(classes),'outside_masks':511,'saving':saving,
             'rank_bound':d['distinct_nonzero_product_terms']-saving,'rewrites':changes}
        results.append(row);print({k:v for k,v in row.items() if k!='rewrites'},flush=True)
    best=min(results,key=lambda x:x['rank_bound'])
    out={'schema':'norrell-rank2-two-macro-refinement/v1','source_witness':path.name,'source_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
         'source_count':d['distinct_nonzero_product_terms'],'copies':33,'best':best,'pair_results':results,'normalized_targets':list(cache.values()),
         'normalized_target_count':len(cache),'encabulator_operations':ops,'support_checks':checks,'cpu_seconds':time.process_time()-start,
         'scope':__doc__,'validity':'Each replacement is exact in four formal X/Y coordinates. Distinct nonempty outside-B masks have disjoint physical supports and cannot meet the outer all-P term. Expand each Z3(k) by its verified three-term primitive.'}
    (HERE/'rank2_macro_lift_results.json').write_text(json.dumps(out,indent=2)+'\n')
    print('BEST',best['rank_bound'],'OPS',ops,'CHECKS',checks,'SECONDS',out['cpu_seconds'])
if __name__=='__main__':main()
