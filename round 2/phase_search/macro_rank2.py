#!/usr/bin/env python3
"""Reuse newly certified primitive identities in an exact signed phase search."""
from signed_phase import *

def main(cap=4,max_triples=24):
 wall=time.monotonic();cpu=time.process_time()
 source=HERE.parent/"block_search/inherited_block_results.json"
 data=json.loads(source.read_text())
 blocks=[x for x in data["blocks"] if x["size"] in [1,2,4,5,7,8,10,11,13,16,17,19,20,23]]
 F=support_array(cap+1);R=transform(F,cap+1);del F
 N=cap+1;shape=(N,)*8;T=np.zeros(shape,dtype=np.int64);axes=[]
 for axis in range(8):
  sh=[1]*8;sh[axis]=N;a=np.arange(N,dtype=np.int64).reshape(sh);axes.append(a);T+=a
 minimum={};total=0;trace=[];original=baseline()
 base_outer=np.array([3**(t+2) for t in range(max_triples+1)],dtype=np.int64)
 for block in blocks:
  size,cost=block["size"],block["cost"]
  limit=max_triples
  while 4**(limit+1)*max(cost,3)+3**(limit+3)*cost>=2**63:
   limit-=1
  for axis in range(8):
   rr=diff(R,axis,3-cost)[(slice(0,N),)*8]
   dirs=np.zeros(shape,dtype=np.int64)
   for i in range(0,8,2):dirs+=(axes[i]+axes[i+1]+int(axis in [i,i+1])>0)
   valid=(T>=1)&(T<=limit)&(dirs>=2)
   count=int(valid.sum());total+=count
   for t in range(1,max_triples+1):
    idxs=np.flatnonzero((valid&(T==t)).ravel())
    if not len(idxs):continue
    vals=rr.ravel()[idxs]+base_outer[t]*cost
    j=int(np.argmin(vals));rank=int(vals[j]);counts=decode(idxs[j],N)
    m=3*t+size
    item={"triples":counts,"macro_direction":axis,"macro_size":size,"macro_cost":cost,
          "macro_scalar":block["scalar"],"copies":m,"rank_bound":rank,"columns":COLS}
    if m not in minimum or rank<minimum[m]["rank_bound"]:minimum[m]=item
   trace.append({"stage":"reuse_certified_primitive","macro_size":size,"macro_cost":cost,
                 "direction":axis,"configurations":count,"maximum_triples":limit,
                 "integer_trust_region_shrunk":limit<max_triples,
                 "source_sha256":hashlib.sha256(source.read_bytes()).hexdigest()})
 improvements=[]
 for m,row in minimum.items():
  row["baseline"]=original[m];row["improves_finite"]=row["rank_bound"]<original[m]
  row["beats_asymptotic"]=row["rank_bound"]**21<10552**m
  if row["improves_finite"]:improvements.append(row)
 out={"scope":"All eight nonzero F3^2 directions; 0..4 triples per direction; exactly one certified inherited primitive, assigned to any direction. Total triples <=24 except size-23 primitive, where the integer safety gate lowers the limit to 23.",
      "source_blocks_sha256":hashlib.sha256(source.read_bytes()).hexdigest(),
      "blocks":[{k:b[k] for k in ["size","cost","scalar"]} for b in blocks],
      "candidate_count":total,"best_by_copies":minimum,"finite_improvements":improvements,
      "trace":trace,"cpu_seconds":time.process_time()-cpu,"wall_seconds":time.monotonic()-wall,
      "note":"Counts are valid upper bounds before any collision/cancellation. Scalar Y multipliers are nonzero and do not alter support count."}
 (HERE/"macro_rank2_results.json").write_text(json.dumps(out,indent=2)+"\n")
 print(json.dumps({k:v for k,v in out.items() if k not in ["trace","best_by_copies"]},indent=2),flush=True)

if __name__=="__main__":main()
