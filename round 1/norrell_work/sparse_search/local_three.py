"""Search 3-product-term representations of A^3 + lambda B^3.
Candidates screened modulo 1009; surviving systems re-solved by Encabulator
ObservationFactor over Q after exact cyclotomic regular representation.
"""
from pathlib import Path
from itertools import product,combinations
from fractions import Fraction as F
import sys,json,time,math,argparse
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--all-exact',action='store_true',help='Solve every support exactly, with no modular rejection.')
args=parser.parse_args()
from encabulator_binding import ObservationFactor,Work,provenance
BASE=Path(__file__).parent
p=1009
w=next(x for x in range(2,p) if pow(x,3,p)==1)
inv=[0]+[pow(i,-1,p) for i in range(1,p)]
words=list(product(range(4),repeat=3))
A=[(1,1),(1,w),(1,w*w%p),(0,1)]
vecs=[]
for word in words:
 vecs.append([math.prod(A[a][bit] for a,bit in zip(word,bits))%p for bits in product(range(2),repeat=3)])
def solve(rows):
 r=[x[:] for x in rows];rank=0;piv=[]
 for col in range(3):
  k=next((k for k in range(rank,7) if r[k][col]),None)
  if k is None:continue
  r[rank],r[k]=r[k],r[rank];s=inv[r[rank][col]];r[rank]=[x*s%p for x in r[rank]]
  for i in range(7):
   if i!=rank and r[i][col]:
    z=r[i][col];r[i]=[(a-z*b)%p for a,b in zip(r[i],r[rank])]
  piv.append(col);rank+=1
 if any(row[-1] for row in r[rank:]):return (None,rank)
 c=[0]*3
 for k,col in enumerate(piv):c[col]=r[k][-1]
 return (c,rank)

def mul(x,y):
 a,b=x;c,d=y
 return (a*c-b*d,a*d+b*c-b*d)
omega=((1,0),(0,1),(-1,-1))
def exact(word):
 v=[]
 for bits in product(range(2),repeat=3):
  z=(1,0)
  for a,b in zip(word,bits):
   z=mul(z,((0,0) if a==3 else (1,0)) if b==0 else ((1,0) if a==3 else omega[a]))
  v.append(z)
 return v
exactvec=list(map(exact,words))
start=time.monotonic();candidates=[];accepted={};all_solutions=[];ops=0; deficient=0;consistent=0;certificates=0;modular_rejects=0
for inds in combinations(range(64),3):
 rows=[[vecs[j][i] for j in inds]+[int(i==0)] for i in range(7)]
 c,rank=solve(rows)
 if rank<3:deficient+=1
 if c is None and rank==3:
  modular_rejects+=1
  if not args.all_exact:continue
 candidates.append(inds)
 vs=[exactvec[j] for j in inds]
 rr=[];rhs=[]
 for i in range(7):
  # coefficient a+b*w multiplication matrix [[a,-b],[b,a-b]]
  rr.append([F(v[i][0]) for v in vs]+[F(-v[i][1]) for v in vs]);rhs.append(F(i==0))
  rr.append([F(v[i][1]) for v in vs]+[F(v[i][0]-v[i][1]) for v in vs]);rhs.append(F(0))
 budget=Work(10**8,4096)
 fac=ObservationFactor(rr,rhs,6,budget)
 ops+=budget.operations
 if fac.obstruction is not None:
  # Replay every exact inconsistency certificate using plain Fraction arithmetic.
  # This is deliberately separate from Encabulator's row-operation implementation.
  left=fac.solve()['left']
  assert all(sum(x*y for x,y in zip(left,col))==0 for col in zip(*rr))
  assert sum(x*y for x,y in zip(left,rhs))!=0
  certificates+=1
  continue
 assert c is not None or rank<3, 'A modular screening false negative was found'
 consistent+=1
 co=[(fac.point[j],fac.point[j+3]) for j in range(3)]
 lam=(F(0),F(0))
 for c,v in zip(co,vs):
  h=mul(c,v[-1]);lam=tuple(a+b for a,b in zip(lam,h))
 assert len(fac.pivots)==6, 'Free exact coefficients require separate lambda range analysis'
 # Independently recompute all original cyclotomic coordinates.
 for i in range(8):
  z=[F(0),F(0)]
  for c,v in zip(co,vs):
   h=mul(c,v[i]);z=[a+b for a,b in zip(z,h)]
  assert tuple(z)==((F(1),F(0)) if i==0 else lam if i==7 else (F(0),F(0)))
 key=','.join(map(str,lam))
 assert all(c==(F(1,3),F(0)) for c in co)
 first=words[inds[0]]
 assert set(words[j] for j in inds)=={tuple((a+k)%3 for a in first) for k in range(3)}
 record={'lambda':list(map(str,lam)),'support':[list(words[j]) for j in inds],'coefficients':[[str(a),str(b)] for a,b in co]}
 all_solutions.append(record)
 if key not in accepted:
  accepted[key]=record
result={'mode':'all_exact' if args.all_exact else 'modular_screen_then_exact','prime':p,'omega_mod_p':w,'support_count':math.comb(64,3),'exact_systems':len(candidates),'rank_deficient_modular_systems':deficient,'modular_full_rank_rejections':modular_rejects,'exact_consistent_supports':consistent,'independently_replayed_inconsistency_certificates':certificates,'exact_lambda_count':len(accepted),'solutions':list(accepted.values()),'encabulator_operations':ops,**provenance(),'elapsed_seconds':time.monotonic()-start,'scope':'Exhaustive supports of at most 3 distinct products drawn from B,P0,P1,P2 for triple-cat targets A^3+lambda B^3. All consistent supports have full exact column rank, so arbitrary complex coefficients cannot produce further lambda values.'}
result['all_consistent_supports']=all_solutions
(BASE/('local_three_all_exact_results.json' if args.all_exact else 'local_three_results.json')).write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
