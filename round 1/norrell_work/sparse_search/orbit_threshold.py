from pathlib import Path
from itertools import groupby
from fractions import Fraction as F
import sys,math,json,time
from encabulator_binding import Span,provenance
# Reuse polynomial constructors without rerunning the experimental driver.
p=Path(__file__).with_name('symmetric_orbits.py');ctx={'__file__':str(p)}
exec(p.read_text().split('results=[]')[0],ctx)
poly=ctx['poly'];Work=ctx['Work'];ObservationFactor=ctx['ObservationFactor']
out=[]
for m in [8,10,13,16,18,21,24,27]:
 start=time.monotonic();candidates=[]
 for a in range(m+1):
  for b in range(m+1-a):
   for c in range(m+1-a-b):
    ds=(a,b,c,m-a-b-c);cost=math.factorial(m)//math.prod(math.factorial(i) for i in ds)
    candidates.append((cost,ds))
 work=Work(10**9,16384);span=Span(2*(m+1),work);t=[F(1)]+[F(0)]*(2*m+1);n=0;last=0;history=[];accepted=[]
 for cost,group in groupby(sorted(candidates),key=lambda x:x[0]):
  for _,ds in group:
   v=poly(ds);r=[F(a) for a,b in v]+[F(b) for a,b in v];ir=[F(-b) for a,b in v]+[F(a-b) for a,b in v]
   span.insert(r);span.insert(ir);accepted.append((ds,r,ir));n+=1
  residual,co=span.reduce(t)
  history.append({'cost':cost,'orbits':n,'rational_rank':len(span.basis),'target_spanned':not any(residual)})
  if not any(residual):
   # Witness that prior threshold cannot span the target.
   prior=[(ds,r,ir) for ds,r,ir in accepted if math.factorial(m)//math.prod(math.factorial(i) for i in ds)<cost]
   cols=[col for ds,r,ir in prior for col in [r,ir]];rows=[list(row) for row in zip(*cols)]
   fac=ObservationFactor(rows,t,len(cols),work);assert fac.obstruction is not None
   left=fac.solve()['left'];assert all(sum(a*b for a,b in zip(left,col))==0 for col in cols);assert sum(a*b for a,b in zip(left,t))
   ans={'m':m,'minimum_possible_largest_orbit':cost,'full_orbit_term_lower_bound':cost,'prior_threshold':last,'orbits_needed_for_span':n,'history':history,'prior_obstruction':[str(v) for v in left],'ops':work.operations,**provenance(),'seconds':time.monotonic()-start}
   out.append(ans);print(m,cost,n,len(span.basis),flush=True);break
  last=cost
Path(__file__).with_name('orbit_threshold_results.json').write_text(json.dumps(out,indent=2))
