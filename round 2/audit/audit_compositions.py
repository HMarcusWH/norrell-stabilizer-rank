#!/usr/bin/env python3
"""Independent exact composition/count/residue audit; no search helpers imported."""
import argparse
from collections import Counter
import csv
from fractions import Fraction as Q
import hashlib
from itertools import product,combinations
import json
from math import comb,prod
import os
from pathlib import Path
import time

ROOT=Path(__file__).resolve().parent
EXTRAS=(0,4,5,7,8,10,11,13,16,17,19,20,23)

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()

def tail(costs):
    """Closed integer elementary-symmetric count, independent of recurrence."""
    counts=Counter(costs)
    all_zero=prod(costs)
    one=sum(multiplicity*(all_zero//cost) for cost,multiplicity in counts.items())
    two=sum(comb(multiplicity,2)*(all_zero//(cost*cost))
            for cost,multiplicity in counts.items() if multiplicity>=2)
    two+=sum(counts[x]*counts[y]*(all_zero//(x*y)) for x,y in combinations(counts,2))
    return prod(cost+1 for cost in costs)-all_zero-one-two

def family_count(costs,refine):
    saving=0
    if refine and 1 in costs and len(costs)>1:
        others=list(costs);others.remove(1);others.remove(min(others))
        saving=tail(others)
    return 3*prod(costs)+tail(costs)-saving,saving

def exhaustive_minima(catalogue,refine):
    minima={};tested=0
    for extra,t,p,s in product(EXTRAS,range(33),range(5),range(7)):
        m=extra+3*t+2*p+s
        if not 1<=m<=100:continue
        tested+=1
        costs=[3]*t+[2]*p+[1]*s+([catalogue[extra]] if extra else [])
        count,saving=family_count(costs,refine)
        if count<minima.get(m,10**100):minima[m]=count
    assert tested==12622
    return minima

def close(base,added):
    catalogue=dict(base)
    for m,count in added.items():catalogue[m]=min(catalogue.get(m,count),count)
    best=[1]
    for n in range(1,1001):best.append(min(count*best[n-m] for m,count in catalogue.items() if m<=n))
    return catalogue,best

def c(n):return -sum(comb(n,k)*(-1)**(n-k) for k in range(3,n+1,3))

def validate_residues(certificate,blocks,best):
    period=certificate['eventual_period'];growth=certificate['eventual_growth']
    assert period==21 and growth==10552 and blocks[21]==growth
    weights={m:Q(count**period,growth**m) for m,count in blocks.items()}
    assert all(value>=1 for value in weights.values())
    rows={row['residue']:row for row in certificate['residues']}
    assert set(rows)==set(range(period))
    potentials={r:Q(row['potential_numerator'],row['potential_denominator']) for r,row in rows.items()}
    assert potentials[0]==1
    for r,row in rows.items():
        assert row['seed_size']==sum(row['blocks'])
        assert row['seed_size']%period==r
        assert row['seed_count']==prod(blocks[m] for m in row['blocks'])
        assert potentials[r]==Q(row['seed_count']**period,growth**row['seed_size'])
        for m,weight in weights.items():assert potentials[(r+m)%period]<=potentials[r]*weight
    threshold=max(row['seed_size'] for row in rows.values())
    assert threshold==certificate['threshold']
    for m in range(threshold,len(best)):
        row=rows[m%period]
        assert best[m]==row['seed_count']*growth**((m-row['seed_size'])//period)
    return period*len(blocks),threshold

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--blocks',type=Path,default=ROOT.parent/'block_search')
    ap.add_argument('--baseline',type=Path,default=Path(os.environ.get('NORRELL_BASELINE',ROOT.parent/'baseline')))
    ap.add_argument('--output',type=Path,default=ROOT/'composition_audit.json')
    args=ap.parse_args();start=time.process_time()
    oldpath=args.baseline/'norrell_work/composition/extended/tensor_envelope_results.json'
    prior_data=json.loads(oldpath.read_text())
    base={row['size']:row['count'] for row in prior_data['blocks']}
    _,prior=close(base,{})
    first_path=args.blocks/'composition_results.json'
    final_path=args.blocks/'second_generation_composition_results.json'
    first=json.loads(first_path.read_text());final=json.loads(final_path.read_text())
    old_costs={int(k):v for k,v in first['old_costs'].items()}
    first_costs={int(k):v for k,v in first['inherited_costs'].items()}
    final_costs={int(k):v for k,v in final['costs'].items()}
    variants=[];computed={}
    specifications=[('old_catalogue',old_costs,False,first['variants']['old_catalogue']),
                    ('inherited_catalogue',first_costs,False,first['variants']['inherited_catalogue']),
                    ('old_plus_fiber',old_costs,True,first['variants']['old_plus_fiber']),
                    ('inherited_plus_fiber',first_costs,True,first['variants']['inherited_plus_fiber']),
                    ('second_generation',final_costs,False,final['variants']['second_generation']),
                    ('second_generation_plus_fiber',final_costs,True,final['variants']['second_generation_plus_fiber'])]
    for name,catalogue,refine,reported in specifications:
        minima=exhaustive_minima(catalogue,refine)
        assert minima=={int(m):row['rank_bound'] for m,row in reported['best_by_copies'].items()}
        assert reported['proposal_count']==12622
        blocks,best=close(base,minima)
        improved=[m for m in range(1,1001) if best[m]<prior[m]]
        declared=reported.get('improved_tensor_sizes_through_1000',reported.get('improved_vs_previous_through_1000'))
        assert improved==declared
        computed[name]=(blocks,best)
        variants.append({'name':name,'proposals_recomputed':12622,'tensor_bounds_recomputed':1000,
                         'improvements_over_prior':len(improved),'all_reported_minima_match':True})
    final_blocks,final_best=computed['second_generation_plus_fiber']
    _,first_best=computed['inherited_plus_fiber']
    for name in ('second_generation','second_generation_plus_fiber'):
        best=computed[name][1]
        assert [m for m in range(1,1001) if best[m]<first_best[m]]==final['variants'][name]['improved_vs_first_generation_with_fiber']
    ablations=[]
    for reported in final['second_generation_removal_ablations']:
        size=reported['removed_second_generation_size']
        catalogue=dict(final_costs);catalogue[size]=first_costs[size]
        minima=exhaustive_minima(catalogue,True);_,best=close(base,minima)
        changed=[m for m in range(1,1001) if best[m]>final_best[m]]
        assert changed==reported['changed_tensor_sizes']
        assert [m for m,count in minima.items() if count>final['variants']['second_generation_plus_fiber']['best_by_copies'][str(m)]['rank_bound']]==reported['changed_family_minima']
        ablations.append({'removed_size':size,'changed_tensor_sizes':len(changed),'passed':True})
    compact_path=args.blocks/'compact_construction_certificates.json'
    compact=json.loads(compact_path.read_text())
    for row in compact:
        assert sum(row['block_sizes'])==row['copies']
        expected=[3]*row['triples']+[2]*row['pairs']+[1]*row['singletons']+([final_costs[row['extra']]] if row['extra'] else [])
        assert expected==row['primitive_costs']
        assert family_count(expected,True)==(row['rank_bound'],row['fiber_saving'])
        n=len(expected)
        assert row['formal_boolean_coefficients_checked']==n+1
        for u in range(n+1):
            assert int(u%3==0)+sum(comb(u,k)*c(k) for k in range(3,u+1))==int(u==0)
        assert row['rank_bound']**21>=10552**row['copies']
    rows=list(csv.DictReader((args.blocks/'tensor_envelope_final.csv').open()))
    assert len(rows)==1001
    used=set()
    for row in rows:
        m=int(row['m']);parts=list(map(int,row['blocks'].split('+'))) if row['blocks'] else []
        assert int(row['previous_tensor_bound'])==prior[m]
        assert int(row['first_generation_tensor_bound'])==first_best[m]
        assert int(row['tensor_bound'])==final_best[m]
        assert sum(parts)==m and prod(final_blocks[k] for k in parts)==final_best[m]
        used.update(k for k in parts if final_blocks[k]<base[k])
    assert sorted(used)==final['used_new_generators']==sorted(row['copies'] for row in compact)
    inequalities,threshold=validate_residues(final['residue_certificate'],final_blocks,final_best)
    assert final['uniform_remainder_bound']==max(final_best[:21])==7671
    # Negative control: alter one claimed potential without changing its path.
    bad=json.loads(json.dumps(final['residue_certificate']))
    bad['residues'][1]['potential_numerator']+=1
    rejected=False
    try:validate_residues(bad,final_blocks,final_best)
    except AssertionError:rejected=True
    assert rejected
    out={'status':'pass','generator_sha256':sha(__file__),'input_sha256':{
             'prior_tensor_generators':sha(oldpath),'first_generation_results':sha(first_path),
             'second_generation_results':sha(final_path),'compact_constructions':sha(compact_path),
             'final_tensor_csv':sha(args.blocks/'tensor_envelope_final.csv')},
         'variant_audits':variants,'second_generation_removal_ablations':ablations,
         'compact_generators_checked':len(compact),'all_boolean_coefficients_checked':True,
         'final_improved_sizes_through_1000':sum(final_best[m]<prior[m] for m in range(1,1001)),
         'second_generation_improvements_over_first':sum(final_best[m]<first_best[m] for m in range(1,1001)),
         'residue_potential_inequalities_checked':inequalities,'eventual_threshold':threshold,
         'eventual_period':21,'eventual_growth':10552,'uniform_remainder_bound':7671,
         'corrupt_potential_rejected':True,'all_candidate_exponents_at_least_baseline':True,
         'scope':'Exact optimum of the declared finite tensor-generator catalogue, not a lower bound on product-stabilizer rank; compact constructions are upper bounds and can contain further unexploited cancellations',
         'cpu_seconds':time.process_time()-start}
    args.output.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps(out,indent=2))

if __name__=='__main__':main()
