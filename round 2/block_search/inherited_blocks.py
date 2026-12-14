"""Acquire new phase-twisted primitives from exact earlier witnesses.

Transform A->A, B->omega^r B: rotate every P index and multiply the
coefficient by omega^(r*number_of_B_atoms). Removing the pure-B word before
this transform gives a phase-uniform primitive whenever size is coprime to3.
"""
from exact import *
from collections import defaultdict
from itertools import product
import importlib.util,json,math,time

HERE=Path(__file__).resolve().parent
OLD=Path(os.environ.get("NORRELL_BASELINE",str(ROOT/"deliverables/norrell-encabulator-campaign-2026-12-14")))
if not (OLD/'inputs/norrell-product-stabilizer-rank-v1/verify/verify_norrell_product_family.py').is_file():
 candidates=[HERE.parent/'baseline',HERE.parent/'prior_campaign',HERE.parent/'audit/baseline_replay']
 OLD=next((p for p in candidates if (p/'inputs/norrell-product-stabilizer-rank-v1/verify/verify_norrell_product_family.py').is_file()),OLD)
if not (OLD/'inputs/norrell-product-stabilizer-rank-v1/verify/verify_norrell_product_family.py').is_file():
 raise RuntimeError('Set NORRELL_BASELINE to the extracted previous campaign folder containing inputs/ and norrell_work/.')
sp=importlib.util.spec_from_file_location("original_hunt",OLD/"inputs/norrell-product-stabilizer-rank-v1/verify/verify_norrell_product_family.py")
h=importlib.util.module_from_spec(sp);sp.loader.exec_module(h)

def original(t,s):
 D=3**(t+1)
 return {tuple(a):(F(c,D),F(0)) for c,a in h.generate_family_terms(t,s)}

def mixed(m):
 p=next((OLD/"norrell_work/phase_search").glob(f"N-m{m}-mixed-upper-*.json"))
 d=json.loads(p.read_text());D=d["denominator"]
 return {tuple(a):(F(c[0],D),F(c[1],D)) for c,a in d["terms"]}

def from_full(witness):
 n=len(next(iter(witness)));full=dict(witness)
 c=full.pop((3,)*n);assert c!=ZERO
 return {"size":n,"cost":len(full),"scalar":neg(c),"terms":full}

def rotate(block,k):
 n=block["size"];r=(pow(n,-1,3)*k)%3
 out={}
 for word,c in block["terms"].items():
  rotated=tuple((a+r)%3 if a<3 else 3 for a in word)
  out[rotated]=mul(c,W[(r*word.count(3))%3])
 assert len(out)==block["cost"]
 return out

def primitive(size):
 if size==1:return {"size":1,"cost":1,"scalar":ONE,"terms":{(0,):ONE}}
 if size==2:
  return {"size":2,"cost":2,"scalar":(-F(1),F(0)),
          "terms":{(1,1):(F(1,3),F(-1,3)),(2,2):(F(2,3),F(1,3))}}
 if size==3:
  return {"size":3,"cost":3,"scalar":ONE,"terms":{(u,u,u):(F(1,3),F(0)) for u in range(3)}}
 if size in [4,7,12,17,20,23]:return from_full(mixed(size))
 params={5:(1,2),8:(2,2),10:(3,1),11:(3,2),13:(4,1),16:(5,1),19:(6,1)}
 return from_full(original(*params[size]))

def phase_terms(block,k):
 if block["size"]==3:
  return {(u,u,(u+k)%3):(F(1,3),F(0)) for u in range(3)}
 return rotate(block,k)

def atom_vector(word):
 return tensor([(ONE,W[a]) if a<3 else (ZERO,ONE) for a in word])

def main():
 start=time.process_time();records=[];ops=0
 for n in [1,2,3,4,5,7,8,10,11,13,16,17,19,20,23]:
  b=primitive(n)
  assert n%3 or n==3
  validations=[]
  if n<=7:
   for k in range(3):
    terms=phase_terms(b,k);cols=[atom_vector(a) for a in terms]
    target=[ZERO]*(2**n);target[0]=ONE;target[-1]=mul(b["scalar"],W[k])
    co,work=solve(cols,target);ops+=work;assert co is not None
    # The supplied coefficients must separately satisfy every tensor coordinate.
    for j,t in enumerate(target):
     value=ZERO
     for c,v in zip(terms.values(),cols):value=add(value,mul(c,v[j]))
     assert value==t
    validations.append({"phase":k,"exact_equations":2*(2**n),"encabulator_consistent":True,"provided_coefficients_exact":True})
  item={"size":n,"cost":b["cost"],"scalar":serial(b["scalar"]),
        "derivation":"known singleton/pair/triple" if n<=3 else "Delete the nonzero pure-B term of a previously exact full witness; rotate atom indices and coefficient phases.",
        "phase_checks":validations}
  if n in [4,7,8]:
   item["phase_terms"]=[[[serial(c),list(a)] for a,c in phase_terms(b,k).items()] for k in range(3)]
  records.append(item)
 result={"encabulator_revision":"f8169b150b069919f16097961994059162c61d1e","blocks":records,"encabulator_operations":ops,"cpu_seconds":time.process_time()-start,
         "scope":"Blocks of size<=7 additionally solved with Encabulator; larger inherited entries use previously certified full witnesses and the exact rotation lemma. No new rank optimality claim."}
 (HERE/"inherited_block_results.json").write_text(json.dumps(result,indent=2)+"\n")
 print(json.dumps({**result,"blocks":[{k:v for k,v in x.items() if k not in ["phase_terms","phase_checks"]} for x in records]},indent=2))
if __name__=="__main__":main()
