"""Exact Encabulator obstruction tests for fully permutation-orbit decompositions.
Only the four atoms B,P(0),P(1),P(2) are used. Every chosen full orbit must
have equal coefficients; the cost is its number of ordered tensor terms.
"""
from pathlib import Path
from itertools import product
from fractions import Fraction as F
import sys,math,json,time
from encabulator_binding import ObservationFactor,Work,provenance
BASE=Path(__file__).parent
omegas=[(1,0),(0,1),(-1,-1)]
def mul(x,y):
 a,b=x;c,d=y
 return (a*c-b*d,a*d+b*c-b*d)
def poly(counts):
 out=[(1,0)]
 for n,w in zip(counts[:3],omegas):
  for _ in range(n):
   nxt=[(0,0)]*(len(out)+1)
   for j,v in enumerate(out):
    z=mul(v,w);nxt[j]=tuple(a+b for a,b in zip(nxt[j],v));nxt[j+1]=tuple(a+b for a,b in zip(nxt[j+1],z))
   out=nxt
 return [(0,0)]*counts[3]+out
results=[]
for m,cap in [(3,3),(4,6),(5,9),(6,15),(8,35),(10,91),(11,138),(13,322),(15,834),(16,1210),(18,2880),(19,4789),(21,10551),(24,40749)]:
 start=time.monotonic();counts=[];costs=[];polys=[]
 for a in range(m+1):
  for b in range(m+1-a):
   for c in range(m+1-a-b):
    d=m-a-b-c;k=math.factorial(m)//(math.factorial(a)*math.factorial(b)*math.factorial(c)*math.factorial(d))
    if k<=cap:counts.append((a,b,c,d));costs.append(k);polys.append(poly((a,b,c,d)))
 n=len(polys);rows=[];rhs=[]
 for i in range(m+1):
  rows.append([F(v[i][0]) for v in polys]+[F(-v[i][1]) for v in polys]);rhs.append(F(i==0))
  rows.append([F(v[i][1]) for v in polys]+[F(v[i][0]-v[i][1]) for v in polys]);rhs.append(F(0))
 work=Work(10**9,16384)
 fac=ObservationFactor(rows,rhs,2*n,work)
 res={'m':m,'rank_target_below':cap+1,'allowed_orbits':n,'encabulator_rational_rank':len(fac.pivots),'operations':work.operations}
 if fac.obstruction is not None:
  cert=fac.solve()['left']
  assert all(sum(a*b for a,b in zip(cert,col))==0 for col in zip(*rows))
  pairing=sum(a*b for a,b in zip(cert,rhs));assert pairing
  res.update(status='exact_impossibility_within_orbit_ansatz',left_annihilator=[str(v) for v in cert],rhs_pairing=str(pairing))
 else:
  coeff=fac.point;used=[j for j in range(n) if coeff[j] or coeff[n+j]]
  for row,rhsval in zip(rows,rhs):assert sum(a*b for a,b in zip(row,coeff))==rhsval
  res.update(status='feasible_span_only',greedy_term_count=sum(costs[j] for j in used),greedy_support=[{'counts':counts[j],'cost':costs[j],'coefficient':[str(coeff[j]),str(coeff[n+j])]} for j in used])
 res['elapsed_seconds']=time.monotonic()-start
 results.append(res)
 print(m,res['status'],res.get('greedy_term_count'),n,len(fac.pivots),work.operations,flush=True)
(BASE/'symmetric_orbit_results.json').write_text(json.dumps({**provenance(),'scope':'Equal coefficients within full permutation orbits of four local atoms. All candidate orbits with individual cost below target are included. Inconsistent-span certificates are exact Q(omega) obstructions only within this ansatz.','results':results},indent=2))
