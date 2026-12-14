#!/usr/bin/env python3
"""Independent Python-integer audit of saved phase-code minima.

No NumPy, binomial-transform routine, or finite-difference routine is used.
The audit evaluates the full character sum in Z[omega] for every selected
multicount, then sums exact binomial weights. Small pair witnesses are also
expanded, merged by atom word, and checked in all 2^m formal A/B coordinates.
"""
from collections import defaultdict
from functools import lru_cache
from itertools import product
from math import comb, prod
from pathlib import Path
import hashlib, json, time

HERE=Path(__file__).resolve().parent
W=((1,0),(0,1),(-1,-1))
FILES=('signed_rank2_results.json','signed_rank2_mixed_results.json',
       'rank3_results.json','macro_rank2_results.json')

def mul(x,y):
 a,b=x;c,d=y
 return a*c-b*d,a*d+b*c-b*d

def add(x,y): return x[0]+y[0],x[1]+y[1]

@lru_cache(None)
def power(e,n):
 out=(1,0);base=(W[e][0]-1,W[e][1])
 for _ in range(n):out=mul(out,base)
 return out

@lru_cache(None)
def coefficient(columns,counts):
 """Direct integer character sum; explicitly verify the imaginary residual."""
 r=len(columns[0]);q=3**r;s=(0,0)
 for z in product(range(3),repeat=r):
  v=(1,0)
  for h,k in zip(columns,counts):
   if k:
    e=sum(x*y for x,y in zip(z,h))%3
    v=mul(v,power(e,k))
    if v==(0,0):break
  s=add(s,v)
 assert s[1]==0 and s[0]%q==0
 return (-1)**sum(counts)-s[0]//q

def groups_for(row):
 columns=tuple(map(tuple,row['columns']))
 counts=row.get('triples',row.get('counts'))
 groups=[(i,n,3) for i,n in enumerate(counts) if n]
 for key,cost in [('pair_direction',2),('single_direction',1)]:
  if row.get(key) is not None:groups.append((row[key],1,cost))
 if 'macro_direction' in row:groups.append((row['macro_direction'],1,row['macro_cost']))
 return columns,groups

def audit_count(row):
 columns,groups=groups_for(row);outer=3**len(columns[0])*prod(p**n for _,n,p in groups)
 correction=0;checked=0;nonzero=0;maxabs=0
 for selected in product(*(range(n+1) for _,n,_ in groups)):
  counts=[0]*len(columns);weight=1
  for k,(i,n,p) in zip(selected,groups):
   counts[i]+=k;weight*=comb(n,k)*p**(n-k)
  c=coefficient(columns,tuple(counts));checked+=1;maxabs=max(maxabs,abs(c))
  if c:
   correction+=weight;nonzero+=1
 assert outer+correction==row['rank_bound'],(row,outer,correction)
 assert (row['rank_bound']**21<10552**row['copies'])==row['beats_asymptotic']
 return dict(copies=row['copies'],rank_bound=row['rank_bound'],outer_terms=outer,
             correction_terms=correction,multicounts_checked=checked,
             nonzero_multicounts=nonzero,max_coefficient_absolute_value=maxabs,
             imaginary_residual=0,integer_count_residual=0)

def local(size,k):
 if size==1:return 1,1,[((1,0),(k,))]
 if size==2:return 3,-1,[((1,-1),((1+2*k)%3,)*2),((2,1),((2+2*k)%3,)*2)]
 if size==3:return 3,1,[((1,0),(u,u,(u+k)%3)) for u in range(3)]
 raise ValueError(size)

def tensor(lists):
 out=[((1,0),())]
 for terms in lists:out=[(mul(c,d),a+b) for c,a in out for d,b in terms]
 return out

def pair_witness(row):
 columns=tuple(map(tuple,row['columns']));blocks=[]
 for i,n in enumerate(row['triples']):blocks.extend([(3,columns[i])]*n)
 if row.get('pair_direction') is not None:blocks.append((2,columns[row['pair_direction']]))
 if row.get('single_direction') is not None:blocks.append((1,columns[row['single_direction']]))
 locals0=[local(s,0) for s,h in blocks];den=9*prod(d for d,y,t in locals0);raw=[]
 for z in product(range(3),repeat=2):
  raw.extend(tensor([local(s,sum(a*b for a,b in zip(z,h))%3)[2] for s,h in blocks]))
 for selected in product(range(2),repeat=len(blocks)):
  counts=[0]*len(columns)
  for take,(s,h) in zip(selected,blocks):counts[columns.index(h)]+=take
  c=coefficient(columns,tuple(counts))
  if not c:continue
  lists=[];d=1
  for take,(s,h),(di,y,terms) in zip(selected,blocks,locals0):
   if take:lists.append([((y,0),(3,)*s)])
   else:lists.append(terms);d*=di
  scale=c*(den//d)
  raw.extend([((scale*a,scale*b),word) for (a,b),word in tensor(lists)])
 assert len(raw)==row['rank_bound']
 combined=defaultdict(lambda:(0,0))
 for c,word in raw:combined[word]=add(combined[word],c)
 unique_before=len(combined);terms=[(c,word) for word,c in sorted(combined.items()) if c!=(0,0)]
 m=row['copies'];acc=[(0,0)]*(2**m)
 for c,word in terms:
  polynomial=[c]
  for atom in word:
   a,b=((0,0),(1,0)) if atom==3 else ((1,0),W[atom])
   polynomial=[v for x in polynomial for v in (mul(x,a),mul(x,b))]
  acc=[add(x,y) for x,y in zip(acc,polynomial)]
 assert acc[0]==(den,0) and all(v==(0,0) for v in acc[1:])
 name=f'pair-dedup-m{m}.json'
 witness=dict(schema='norrell-product-witness/v1',copies=m,denominator=den,
              atom_order=['P0','P1','P2','B'],coefficient_ring='Z[omega]; omega^2+omega+1=0',
              raw_terms=len(raw),rank_bound=len(terms),terms=terms,
              source_configuration=row,full_ab_coefficients_checked=2**m)
 (HERE/name).write_text(json.dumps(witness,separators=(',',':'))+'\n')
 return dict(copies=m,raw_terms=len(raw),unique_atom_words_before_cancellation=unique_before,
             zero_coefficients_removed=unique_before-len(terms),deduplicated_rank_bound=len(terms),
             prior_bound=row['baseline'],improves_prior=len(terms)<row['baseline'],
             full_ab_coefficients_checked=2**m,residual=0,witness=name)

def main():
 cpu=time.process_time();wall=time.monotonic();audits=[];pairs=[]
 for name in FILES:
  path=HERE/name;data=json.loads(path.read_text());rows=list(data['best_by_copies'].values())
  checks=[audit_count(row) for row in rows]
  audits.append(dict(file=name,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                     saved_minima_checked=len(checks),checks=checks))
  if name=='signed_rank2_mixed_results.json':
   pairs=[pair_witness(row) for row in rows if row['copies']<=12 and row.get('pair_direction') is not None]
 result=dict(method='Arbitrary-precision integer character sums and direct binomial weighting, independent of NumPy transforms',
             minima_checked=sum(x['saved_minima_checked'] for x in audits),
             distinct_coefficient_queries=coefficient.cache_info().misses,
             audits=audits,pair_deduplication=pairs,
             cpu_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-wall,
             scope='Saved minimum for every copy number in all four scans. Pair atom deduplication is exhaustive only for the six saved pair minima with m<=12; larger pair/macro scans retain generic upper counts.')
 (HERE/'selected_candidate_audit.json').write_text(json.dumps(result,indent=2)+'\n')
 print(json.dumps({k:v for k,v in result.items() if k!='audits'},indent=2),flush=True)

if __name__=='__main__':main()
