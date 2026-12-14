"""Explicit exact product-stabilizer witnesses from mixed Norrell cat blocks.
All coefficient arithmetic is in Z[omega]; a single power-of-three denominator
is recorded. This is a new bounded research adapter, not an upstream Lean proof.
"""
from itertools import product,combinations
from collections import defaultdict
from pathlib import Path
import json,sys,importlib.util,math,random,time,os
OUT=Path(__file__).resolve().parent
ARCHIVE=Path(os.environ.get('HUNT_ARCHIVE',OUT.parents[1]/'inputs/norrell-product-stabilizer-rank-v1'))
spec=importlib.util.spec_from_file_location('hunt_verifier',ARCHIVE/'verify/verify_norrell_product_family.py')
h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
M=h.zmul;ADD=h.zadd;W=h.OMEGA_POWS

def tensor(lists):
 out=[((1,0),())]
 for terms in lists:
  out=[(M(a,b),u+v) for a,u in out for b,v in terms]
 return out

def twisted(size,k):
 """Return e, terms, y such that sum terms = 3^e*(A^size+omega^k*y*B^size)."""
 k%=3
 if size==1:return 0,[((1,0),(k,))],1
 if size==2:
  r=2*k%3
  return 1,[((1,-1),((1+r)%3,)*2),((2,1),((2+r)%3,)*2)],-1
 if size==3:return 1,[((1,0),(u,u,(u+k)%3)) for u in range(3)],1
 if size in (5,7):
  sizes=[3,1,1] if size==5 else [3,3,1]
  # Three-block character average leaves only none/all Y; place target k in last child.
  exps=[twisted(s,0)[0] for s in sizes];exp=1+sum(exps)
  terms=[]
  for u in range(3):terms+=tensor([twisted(s,(u+(k if i==2 else 0))%3)[1] for i,s in enumerate(sizes)])
  return exp,terms,1
 if size==4:
  # 3(A^4-4 omega^k B^4) = sum_u P(u+k)^4 -3 sum_i P(k)_i B_other^3.
  terms=[((1,0),((u+k)%3,)*4) for u in range(3)]
  for i in range(4):terms.append(((-3,0),tuple(k if j==i else 3 for j in range(4))))
  return 1,terms,-4
 raise ValueError(size)

def check_local():
 results=[]
 for size in [1,2,3,4,5,7]:
  for k in range(3):
   e,terms,y=twisted(size,k)
   acc0,acc1=eval_exhaustive(size,terms)
   target0,target1=h.target_norA_power(size,3**e)
   add=M(W[k],(y*((-1)**size)*3**e,0))
   assert all(a==x+add[0] and b==z+add[1] for a,b,x,z in zip(acc0,acc1,target0,target1))
   results.append({'size':size,'k':k,'rank_bound':len(terms),'amplitudes':3**size,'denominator_exponent':e,'B_scalar':y})
 return results

def eval_exhaustive(size,terms):
 # Reuse the supplied standalone verifier as an independent local arithmetic route.
 ra,rb=h.eval_exhaustive_product_sum(size,[(c[0],a) for c,a in terms if c[0]])
 sa,sb=h.eval_exhaustive_product_sum(size,[(c[1],a) for c,a in terms if c[1]])
 return [a-d for a,d in zip(ra,sb)],[b+c-d for b,c,d in zip(rb,sa,sb)]

def family(sizes):
 n=len(sizes);blocks=[twisted(s,0) for s in sizes];E=1+sum(b[0] for b in blocks);out=[]
 for k in range(3):out+=tensor([twisted(s,k)[1] for s in sizes])
 for card in range(3,n+1):
  cu=h.incl_excl_coeff(card)
  for Ts in combinations(range(n),card):
   T=set(Ts);e=sum(blocks[i][0] for i in range(n) if i not in T)
   lists=[[((blocks[i][2],0),(3,)*s)] if i in T else blocks[i][1] for i,s in enumerate(sizes)]
   factor=cu*3**(E-e)
   for c,a in tensor(lists):out.append(((factor*c[0],factor*c[1]),a))
 combined=defaultdict(lambda:(0,0))
 for c,a in out:combined[a]=ADD(combined[a],c)
 terms=[(c,a) for a,c in sorted(combined.items()) if c!=(0,0)]
 return {'schema':'norrell-product-witness/v1','source':'mixed cat blocks with ternary phase averaging and Boolean Mobius inversion','block_sizes':sizes,'copies':sum(sizes),'denominator':3**E,'denominator_exponent':E,'unnormalized_target':'A^m; A=(1,1,-2)','atom_order':['P0','P1','P2','B'],'coefficient_ring':'Z[omega], omega^2+omega+1=0','rank_bound':len(terms),'raw_terms':len(out),'terms':[[list(c),list(a)] for c,a in terms]}

def verify_raw(witness,exhaustive=False,probes=128):
 size=witness['copies'];D=witness['denominator'];terms=witness['terms']
 if exhaustive:
  a,b=eval_exhaustive(size,terms);t,_=h.target_norA_power(size,D)
  assert a==t and not any(b)
 rng=random.Random(20261214)
 xs=[(0,)*size,(1,)*size,(2,)*size]
 xs+=[tuple([2]*i+[0]*(size-i)) for i in range(size+1)]
 xs+=[tuple(rng.randrange(3) for _ in range(size)) for _ in range(probes)]
 for x in xs:
  s=(0,0)
  for c,a in terms:
   p=tuple(c)
   for aa,xx in zip(a,x):p=M(p,h.ATOMS[aa][xx])
   s=ADD(s,p)
  assert s==(D*(-2)**x.count(2),0)
 return {'full_amplitudes':3**size if exhaustive else None,'deterministic_raw_probes':len(xs)}

def check_boolean_identity(n):
 # Independent coefficient-level equality in arbitrary distinct formal X_i,Y_i.
 for u in range(n+1):
  lhs=int(u%3==0)+sum(math.comb(u,r)*h.incl_excl_coeff(r) for r in range(3,u+1))
  assert lhs==int(u==0)
 return n+1

def main():
 start=time.time();local=check_local();print('LOCAL PASS',len(local),flush=True)
 cases={4:[2,1,1],7:[3,2,1,1],12:[3]*3+[2,1],17:[3]*5+[2],20:[3]*6+[2],23:[3]*6+[5]}
 receipts=[]
 for m,sizes in cases.items():
  w=family(sizes);fn=OUT/f'N-m{m}-mixed-upper-{w["rank_bound"]}.json';fn.write_text(json.dumps(w,separators=(',',':'))+'\n')
  checks=verify_raw(w,exhaustive=m<=7,probes=32 if m>7 else 0)
  rec={k:v for k,v in w.items() if k!='terms'};rec.update(checks);rec['witness']=fn.name;rec['boolean_coefficients_checked']=check_boolean_identity(len(sizes));receipts.append(rec)
  print('WITNESS PASS',m,w['rank_bound'],checks,flush=True)
 out={'local_block_checks':local,'witnesses':receipts,'elapsed_seconds':time.time()-start,'scope':'Exact constructions with independently checked local identities and general formal-polynomial Mobius identity. Full direct amplitude evaluation at m4 and m7; larger witnesses raw-probe checked and structurally verified, not Lean compiled by this adapter.'}
 (OUT/'nested_witness_receipts.json').write_text(json.dumps(out,indent=2)+'\n')
if __name__=='__main__':main()
