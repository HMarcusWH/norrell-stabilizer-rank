"""One final deterministic inheritance pass on the frozen composition tuples.

Preserves all first-generation files. Independently audited improved full
witnesses yield new phase-uniform primitives by removing their pure-B term
and applying an invertible, explicitly checked local linear substitution.
"""
from compositions import *
from fiber_refinement import formal_check

SIZES=[11,13,16,19]

def transform(v,r):
    # Basis A=(1,1,-2), B=(-1,-1,-1), C=(1,-1,0) has nonzero determinant.
    a=scale(F(1,6),add(add(v[0],v[1]),scale(-2,v[2])))
    b=scale(-F(1,3),add(add(v[0],v[1]),v[2]))
    cc=scale(F(1,2),add(v[0],neg(v[1])))
    b=mul(b,W[r])
    return [add(add(a,neg(b)),cc),add(add(a,neg(b)),neg(cc)),add(scale(-2,a),neg(b))]

def acquire():
    a=[ONE,ONE,(-F(2),F(0))];b=[(-F(1),F(0))]*3
    for r in range(3):
        assert transform(a,r)==a and transform(b,r)==[mul(x,W[r]) for x in b]
        for k in range(3):
            p=[add(x,mul(W[k],y)) for x,y in zip(a,b)]
            assert transform(p,r)==[add(x,mul(W[(k+r)%3],y)) for x,y in zip(a,b)]
    rows=[];costs=dict(NEW_COST)
    for n in SIZES:
        p=next(HERE.glob(f'N-m{n}-fiber-upper-*.json'));d=json.loads(p.read_text());D=d['denominator']
        full={tuple(w):(F(v[0],D),F(v[1],D)) for v,w in d['terms']}
        assert len(full)==d['rank_bound']
        block=from_full(full)
        assert block['scalar']!=ZERO and block['cost']==d['rank_bound']-1
        phases=[]
        for k in range(3):
            r=pow(n,-1,3)*k%3
            terms=rotate(block,k)
            assert len(terms)==block['cost'] and (3,)*n not in terms and all(c!=ZERO for c in terms.values())
            assert (r*n)%3==k
            canonical=json.dumps([[serial(c),list(w)] for w,c in sorted(terms.items())],separators=(',',':'))
            phases.append({'phase':k,'local_rotation':r,'terms':len(terms),'rotated_target_scalar':serial(mul(block['scalar'],W[k])),
                           'coefficient_rotation_verified':True,'canonical_phase_sha256':hashlib.sha256(canonical.encode()).hexdigest()})
        costs[n]=block['cost']
        rows.append({'size':n,'old_inherited_cost':NEW_COST[n],'new_cost':block['cost'],'scalar':serial(block['scalar']),
                     'source_witness':p.name,'source_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
                     'removed_pure_B_coefficient':serial(neg(block['scalar'])),'phases':phases})
    catalogue={'scope':'One final inheritance pass from five independently audited full witnesses; size12 excluded because uniform global phase rotation requires gcd(n,3)=1.',
               'sizes':rows,'local_linear_substitution':{'basis':['A=(1,1,-2)','B=(-1,-1,-1)','C=(1,-1,0)'],'rule':'A -> A, B -> omega^r B, C -> C',
               'checks':'All A/B/P0/P1/P2 images checked for all3 phases. Tensoring gives B^n -> omega^(r*n) B^n. Every B letter in an atom word contributes omega^r to its coefficient.'}}
    (HERE/'second_generation_catalogue.json').write_text(json.dumps(catalogue,indent=2)+'\n')
    return costs,catalogue

def main():
    start=time.process_time();costs,cat=acquire()
    baseline=json.loads((OLD/'norrell_work/composition/extended/tensor_envelope_results.json').read_text())
    base={row['size']:{'copies':row['size'],'rank_bound':row['count'],'source':'previous campaign'} for row in baseline['blocks']}
    _,prior,_=closure(base,{})
    first,_=search(NEW_COST,True);_,first_best,_=closure(base,first)
    variants={};cl={}
    for name,refine in [('second_generation',False),('second_generation_plus_fiber',True)]:
        mins,n=search(costs,refine);blocks,best,parts=closure(base,mins)
        assert all(row['rank_bound']**21>=10552**m for m,row in mins.items())
        variants[name]={'proposal_count':n,'best_by_copies':mins,'improved_vs_previous_through_1000':[m for m in range(1,1001) if best[m]<prior[m]],
                        'improved_vs_first_generation_with_fiber':[m for m in range(1,1001) if best[m]<first_best[m]]}
        cl[name]=(blocks,best,parts)
    blocks,best,parts=cl['second_generation_plus_fiber'];ablations=[]
    for n in SIZES:
        reverted=dict(costs);reverted[n]=NEW_COST[n]
        mins,tested=search(reverted,True);_,bb,_=closure(base,mins)
        ablations.append({'removed_second_generation_size':n,'restored_first_generation_cost':NEW_COST[n],'second_generation_cost':costs[n],
                          'proposal_count':tested,'changed_tensor_sizes':[m for m in range(1,1001) if bb[m]>best[m]],
                          'changed_family_minima':[m for m,row in mins.items() if row['rank_bound']>variants['second_generation_plus_fiber']['best_by_copies'][m]['rank_bound']]})
    cert=residual_certificate(blocks,best)
    active=[row for m,row in blocks.items() if row['rank_bound']<base[m]['rank_bound']]
    # Compact construction certificates for each nonbaseline generator that the
    # final optimal composition actually uses in the recorded m<=1000 range.
    used=sorted({m for path in parts for m in path if blocks[m]['rank_bound']<base[m]['rank_bound']})
    compact=[]
    for m in used:
        row=blocks[m];sizes=row['block_sizes'];N=len(sizes)
        for u in range(N+1):
            assert int(u%3==0)+sum(math.comb(u,k)*c(k) for k in range(3,u+1))==int(u==0)
        compact.append({**row,'schema':'norrell-rank-one-inherited-compact/v1','formal_boolean_coefficients_checked':N+1,
                        'phase_average':'(1/3) sum_k tensor_i (A^size_i + omega^k*y_i*B^size_i)',
                        'correction':'sum_{|T|>=3} c_|T| tensor_{i notin T} Z_i(0) tensor_{i in T} y_i B^size_i',
                        'fiber_rule':'Apply certified one-fixed-singleton-pair rewrite when fiber_saving>0',
                        'primitive_sources':'inherited_block_results.json and second_generation_catalogue.json',
                        'guarantee':'At most rank_bound physical product terms; duplicates may reduce the count.'})
    result={'scope':__doc__,'proposal_domain':{'tuples':12622,'max_copies':100,'max_triples':32,'max_pairs':4,'max_singletons':6,'at_most_one_extra':EXTRAS},
            'costs':costs,'variants':variants,'second_generation_removal_ablations':ablations,
            'finite_improvements_through_100':[{'copies':m,'previous':prior[m],'first_generation_with_fiber':first_best[m],'new':best[m],'composition':parts[m]} for m in range(1,101) if best[m]<prior[m]],
            'new_single_family_generators':active,'used_new_generators':used,'residue_certificate':cert,'uniform_remainder_bound':max(best[:21]),
            'cpu_seconds':time.process_time()-start,'asymptotic_exponent':{'logarithm_base':3,'rank':10552,'copies':21,'decimal':log(10552,3)/21}}
    (HERE/'second_generation_composition_results.json').write_text(json.dumps(result,indent=2)+'\n')
    (HERE/'compact_construction_certificates.json').write_text(json.dumps(compact,indent=2)+'\n')
    with (HERE/'tensor_envelope_final.csv').open('w',newline='') as f:
        w=csv.writer(f);w.writerow(['m','previous_tensor_bound','first_generation_tensor_bound','tensor_bound','blocks'])
        w.writerows((m,prior[m],first_best[m],best[m],'+'.join(map(str,parts[m]))) for m in range(1001))
    print('USED',[(m,blocks[m]['rank_bound'],blocks[m].get('block_sizes')) for m in used])
    print('SECOND GENERATION IMPROVED',len(variants['second_generation_plus_fiber']['improved_vs_first_generation_with_fiber']))
    print('TOTAL IMPROVED',len(variants['second_generation_plus_fiber']['improved_vs_previous_through_1000']))
    print('THRESHOLD',cert['threshold'],'CPU',result['cpu_seconds'])
    print('FINITE',result['finite_improvements_through_100'][:40])
if __name__=='__main__':main()
