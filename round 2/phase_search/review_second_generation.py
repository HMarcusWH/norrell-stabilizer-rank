#!/usr/bin/env python3
"""Cheap independent review of frozen second-generation inputs and algebra.

No witness generator, inherited-block implementation, discovery search, or
exponential amplitude expansion is imported or run. Existing fixed-domain
count comparisons are replayed with integer polynomial arithmetic.
"""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import comb, prod
from pathlib import Path
import csv, hashlib, json, os, time

HERE=Path(__file__).resolve().parent
BLOCK=HERE.parent/'block_search'
AUDIT=HERE.parent/'audit'
OLD=Path(os.environ.get('NORRELL_BASELINE',str(HERE.parents[1]/'deliverables/norrell-encabulator-campaign-2026-12-14')))
W=((Q(1),Q(0)),(Q(0),Q(1)),(Q(-1),Q(-1)))
ZERO=(Q(0),Q(0));ONE=W[0]

def add(x,y):return x[0]+y[0],x[1]+y[1]
def neg(x):return -x[0],-x[1]
def mul(x,y):return x[0]*y[0]-x[1]*y[1],x[0]*y[1]+x[1]*y[0]-x[1]*y[1]
def scale(a,x):return a*x[0],a*x[1]
def ser(x):return [str(x[0]),str(x[1])]
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path):return json.loads(path.read_text())

def substitution(v,r):
 # Independent physical formula: T_r = I + ((omega^r-1)/3) J.
 s=ZERO
 for x in v:s=add(s,x)
 correction=scale(Q(1,3),mul(add(W[r],neg(ONE)),s))
 return [add(x,correction) for x in v]

def check_local_map():
 a=[ONE,ONE,(Q(-2),Q(0))];b=[(Q(-1),Q(0))]*3;c=[ONE,(Q(-1),Q(0)),ZERO]
 checks=0
 for r in range(3):
  assert substitution(a,r)==a and substitution(c,r)==c
  assert substitution(b,r)==[mul(x,W[r]) for x in b]
  for k in range(3):
   p=[add(x,mul(W[k],y)) for x,y in zip(a,b)]
   expected=[add(x,mul(W[(k+r)%3],y)) for x,y in zip(a,b)]
   assert substitution(p,r)==expected
   assert substitution(substitution(p,r),(-r)%3)==p
   checks+=1
  for v in (a,b,c):assert substitution(substitution(v,r),(-r)%3)==v
 return dict(formula='T_r = I + ((omega^r-1)/3) J',basis_determinant=-6,
             invertible=True,atom_phase_checks=checks,physical_residual=0)

def check_inheritance(catalogue):
 prior=read(AUDIT/'fiber_witnesses/receipt.json');assert prior['status']=='pass'
 audited={r['copies']:r for r in prior['witnesses']};rows=[]
 cat={r['size']:r for r in catalogue['sizes']}
 assert set(audited)=={11,12,13,16,19} and set(cat)=={11,13,16,19}
 for n,receipt in sorted(audited.items()):
  path=BLOCK/receipt['witness'];d=read(path);digest=sha(path)
  assert digest==receipt['witness_sha256']
  assert receipt['status']=='pass' and receipt['all_delta_fibers_zero']
  assert d['copies']==n and d['rank_bound']==receipt['term_count']
  den=d['denominator'];full={tuple(word):(Q(v[0],den),Q(v[1],den)) for v,word in d['terms']}
  assert len(full)==len(d['terms'])==d['rank_bound']
  assert all(len(w)==n and all(a in range(4) for a in w) and v!=ZERO for w,v in full.items())
  pure=full.pop((3,)*n);scalar=neg(pure);assert pure!=ZERO
  row=dict(copies=n,witness=path.name,witness_sha256=digest,prior_independent_audit_matches=True,
           full_cost=d['rank_bound'],pure_B_coefficient=ser(pure),inherited_scalar=ser(scalar),nonzero=True)
  if n==12:
   assert all((r*n)%3==0 for r in range(3))
   row.update(inherited=False,reason='Global uniform rotation cannot produce phases1/2 when n is divisible by3; no general noninheritability claim.')
  else:
   claim=cat[n];assert claim['source_witness']==path.name and claim['source_sha256']==digest
   assert claim['new_cost']==len(full)==d['rank_bound']-1
   assert claim['scalar']==ser(scalar) and claim['removed_pure_B_coefficient']==ser(pure)
   phases=[]
   for p in claim['phases']:
    k=p['phase'];r=next(r for r in range(3) if n*r%3==k)
    assert r==p['local_rotation']
    rotated={};inverse={};nontrivial=0
    for word,v in full.items():
     out=tuple((a+r)%3 if a<3 else 3 for a in word)
     correction=W[(r*word.count(3))%3];co=mul(v,correction)
     rotated[out]=co;nontrivial+=co!=v
     back=tuple((a-r)%3 if a<3 else 3 for a in out)
     inverse[back]=mul(co,W[(-r*out.count(3))%3])
    assert inverse==full and len(rotated)==len(full) and (3,)*n not in rotated
    assert all(v!=ZERO for v in rotated.values())
    canonical=json.dumps([[ser(v),list(w)] for w,v in sorted(rotated.items())],separators=(',',':'))
    digest_phase=hashlib.sha256(canonical.encode()).hexdigest()
    assert digest_phase==p['canonical_phase_sha256']
    assert p['rotated_target_scalar']==ser(mul(scalar,W[k]))
    phases.append(dict(phase=k,local_rotation=r,canonical_phase_sha256=digest_phase,
                       coefficient_phase_corrections_nontrivial=nontrivial,exact_inverse_map=True))
   row.update(inherited=True,new_cost=len(full),phase_maps=phases)
  rows.append(row)
 return rows

@lru_cache(None)
def polynomial(costs):
 # Full coefficient vector of product (p_i+x), using arbitrary-size integers.
 v=[1]
 for p in costs:
  out=[0]*(len(v)+1)
  for k,a in enumerate(v):out[k]+=p*a;out[k+1]+=a
  v=out
 return tuple(v)

def count(costs,refine):
 costs=tuple(costs);v=polynomial(costs);value=3*v[0]+sum(v[3:]);saving=0
 if refine and 1 in costs and len(costs)>1:
  outside=list(costs);outside.remove(1);outside.remove(min(outside))
  saving=sum(polynomial(tuple(outside))[3:]);value-=saving
 return value,saving

def replay_fixed_tuples(tuples,costs,refine):
 minima={}
 for extra,t,p,s,m in tuples:
  local=[3]*t+[2]*p+[1]*s+([costs[extra]] if extra else [])
  r,_=count(local,refine)
  if m not in minima or r<minima[m]:minima[m]=r
 return minima

def check_count_rows(rows,costs,refine,tuples):
 valid=set(tuples);out={}
 for m,record in rows.items():
  n=int(m);extra=record['extra'];t=record['triples'];p=record['pairs'];s=record['singletons']
  assert (extra,t,p,s,n) in valid
  local=[3]*t+[2]*p+[1]*s+([costs[extra]] if extra else [])
  sizes=[3]*t+[2]*p+[1]*s+([extra] if extra else [])
  assert local==record['primitive_costs'] and sizes==record['block_sizes'] and sum(sizes)==n
  rank,saving=count(local,refine)
  assert rank==record['rank_bound'] and saving==record['fiber_saving']
  out[n]=rank
 return out

def main():
 start=time.process_time();cat=read(BLOCK/'second_generation_catalogue.json')
 second=read(BLOCK/'second_generation_composition_results.json')
 first=read(BLOCK/'composition_results.json');compact=read(BLOCK/'compact_construction_certificates.json')
 local=check_local_map();inheritance=check_inheritance(cat)
 old={int(k):v for k,v in first['inherited_costs'].items()}
 new={int(k):v for k,v in second['costs'].items()}
 changed={k for k in new if new[k]!=old[k]};assert changed=={11,13,16,19}
 for row in cat['sizes']:
  assert old[row['size']]==row['old_inherited_cost'] and new[row['size']]==row['new_cost']
 domain=second['proposal_domain'];extras=domain['at_most_one_extra']
 tuples=[(e,t,p,s,e+3*t+2*p+s) for e,t,p,s in product(extras,range(33),range(5),range(7)) if 1<=e+3*t+2*p+s<=100]
 assert len(tuples)==len(set(tuples))==domain['tuples']==12622
 assert domain['max_triples']==32 and domain['max_pairs']==4 and domain['max_singletons']==6 and domain['max_copies']==100
 maxblocks=max(t+p+s+bool(e) for e,t,p,s,m in tuples)
 # Independent finite verification that every counted correction is present.
 for u in range(3,maxblocks+1):
  c=-sum(comb(u,k)*(-1)**(u-k) for k in range(3,u+1,3));assert c!=0
 minima={};variants=[]
 arms=[('inherited_plus_fiber',first['variants']['inherited_plus_fiber'],old,True)]
 arms += [(name,record,new,name.endswith('plus_fiber')) for name,record in second['variants'].items()]
 for name,record,costs,refine in arms:
  assert record['proposal_count']==12622
  saved=check_count_rows(record['best_by_copies'],costs,refine,tuples)
  replay=replay_fixed_tuples(tuples,costs,refine);assert saved==replay
  minima[name]=saved;variants.append(dict(variant=name,proposal_count=12622,saved_minima_checked=len(saved),all_fixed_domain_counts_replayed=True))
 ablations=[]
 for row in second['second_generation_removal_ablations']:
  size=row['removed_second_generation_size'];reverted=dict(new);reverted[size]=old[size]
  assert row['proposal_count']==12622 and row['restored_first_generation_cost']==old[size] and row['second_generation_cost']==new[size]
  result=replay_fixed_tuples(tuples,reverted,True)
  changed_minima=[m for m in sorted(result) if result[m]>minima['second_generation_plus_fiber'][m]]
  assert changed_minima==row['changed_family_minima']
  assert all(result[m]>=minima['second_generation_plus_fiber'][m] for m in result)
  ablations.append(dict(restored_size=size,first_generation_cost=old[size],second_generation_cost=new[size],
                        changed_family_minima=changed_minima,reported_changed_tensor_size_count=len(row['changed_tensor_sizes']),
                        only_one_cost_restored=True,proposal_count=12622))
 baseline=read(OLD/'norrell_work/composition/extended/tensor_envelope_results.json')
 generators={r['size']:r['count'] for r in baseline['blocks']}
 for m,v in minima['second_generation_plus_fiber'].items():generators[m]=min(generators[m],v)
 csvrows=list(csv.DictReader((BLOCK/'tensor_envelope_final.csv').open()))
 firstcsv={int(r['m']):r for r in csv.DictReader((BLOCK/'tensor_envelope.csv').open())}
 assert len(csvrows)==1001
 for row in csvrows:
  m=int(row['m']);path=[int(x) for x in row['blocks'].split('+') if x]
  assert sum(path)==m and prod(generators[k] for k in path)==int(row['tensor_bound'])
  assert int(row['first_generation_tensor_bound'])==int(firstcsv[m]['tensor_bound'])
  assert int(row['previous_tensor_bound'])==int(firstcsv[m]['previous_tensor_bound'])
 table={int(r['m']):r for r in csvrows}
 expected=[m for m in range(1,101) if int(table[m]['tensor_bound'])<int(table[m]['previous_tensor_bound'])]
 assert expected==[r['copies'] for r in second['finite_improvements_through_100']]
 for r in second['finite_improvements_through_100']:
  t=table[r['copies']]
  assert r['new']==int(t['tensor_bound']) and r['previous']==int(t['previous_tensor_bound']) and r['first_generation_with_fiber']==int(t['first_generation_tensor_bound'])
  assert r['composition']==[int(x) for x in t['blocks'].split('+') if x]
 for r in compact:
  m=r['copies'];assert r['rank_bound']==generators[m]
  rank,saving=count(r['primitive_costs'],True)
  assert (rank,saving)==(r['rank_bound'],r['fiber_saving'])
  assert sum(r['block_sizes'])==m and r['formal_boolean_coefficients_checked']==len(r['block_sizes'])+1
  for u in range(len(r['block_sizes'])+1):
   cc=lambda k:-sum(comb(k,j)*(-1)**(k-j) for j in range(3,k+1,3))
   assert int(u%3==0)+sum(comb(u,k)*cc(k) for k in range(3,u+1))==int(u==0)
 assert [r['copies'] for r in compact]==second['used_new_generators']
 macro=read(HERE/'macro_rank2_results.json')
 inherited_sha=sha(BLOCK/'inherited_block_results.json');assert inherited_sha==macro['source_blocks_sha256']
 source=(BLOCK/'second_generation.py').read_text()
 for name in ['second_generation_catalogue.json','second_generation_composition_results.json','compact_construction_certificates.json','tensor_envelope_final.csv']:
  assert name in source
 preserved=dict(inherited_catalogue_sha256=inherited_sha,inherited_catalogue_matches_pre_second_generation_phase_receipt=True,
                five_witnesses_match_pre_second_generation_independent_audit=True,
                first_generation_composition_sha256=sha(BLOCK/'composition_results.json'),
                first_generation_tensor_csv_sha256=sha(BLOCK/'tensor_envelope.csv'),
                historical_first_generation_composition_hash_snapshot_available=False,
                qualification='First-generation composition JSON/CSV use distinct output paths and agree mathematically with replay; no pre-pass hash was recorded, so cryptographic historical preservation is not asserted.')
 inputs=['second_generation.py','second_generation_catalogue.json','second_generation_composition_results.json','compact_construction_certificates.json','tensor_envelope_final.csv','composition_results.json','tensor_envelope.csv','inherited_block_results.json']
 receipt=dict(schema='norrell-second-generation-independent-review/v1',status='pass_with_reporting_qualifications',
              input_sha256={n:sha(BLOCK/n) for n in inputs},local_substitution=local,source_witnesses=inheritance,
              preservation=preserved,fixed_domain=dict(tuples=12622,unique_tuples=12622,
              canonical_tuple_sha256=hashlib.sha256(json.dumps(tuples,separators=(',',':')).encode()).hexdigest(),
              max_local_blocks=maxblocks,variants=variants,restoration_ablations=ablations),
              ablation_semantics='Each restoration changes one second-generation primitive cost back to its first-generation cost on exactly the same proposal tuples and previous-campaign base generators. The raw second-generation arm disables direct fiber rewrites but retains primitives descended from fiber-refined witnesses; it is a template ablation, not removal of all fiber ancestry.',
              final_consistency=dict(csv_rows_checked=1001,composition_products_exact=True,
              first_generation_comparison_matches_preserved_csv=True,compact_generators_checked=len(compact),
              finite_improvements_through_100=len(expected),finite_improvements_through_1000=sum(int(r['tensor_bound'])<int(r['previous_tensor_bound']) for r in csvrows[1:]),
              further_improvements_from_second_generation=sum(int(r['tensor_bound'])<int(r['first_generation_tensor_bound']) for r in csvrows[1:])),
              scope='Independent local algebra, phase maps, source hashes, fixed-domain family-count and restoration replay, and finite table consistency. Uses earlier exact full-witness audit receipts; no exponential amplitude expansion. Final tensor-closure optimality and residue inequalities are reviewed by the separate audit track.',
              cpu_seconds=time.process_time()-start)
 (HERE/'second_generation_review.json').write_text(json.dumps(receipt,indent=2)+'\n')
 print(json.dumps({k:v for k,v in receipt.items() if k not in ['source_witnesses','fixed_domain','input_sha256']},indent=2),flush=True)

if __name__=='__main__':main()
