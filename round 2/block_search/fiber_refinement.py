"""Exact singleton-assisted macro-fiber refinement and explicit witnesses.

No numerical fitting: the three-column identity is solved by the pinned
Encabulator and checked directly in Q(omega). The large construction is a
formal Boolean identity, followed by separately verified primitive identities.
"""
from inherited_blocks import *
from macro_fibers import c
from itertools import combinations
from math import lcm


def local_coefficients(u):
    a,b,d=c(u),c(u+1),c(u+2)
    return ((F(a)+F(2*b,3),F(b,3)),
            (-F(2*b,3),-F(b,3)),(F(b+d),-F(b)))


def formal_check():
    cols=[tensor([(ONE,W[k]),(ONE,W[k])]) for k in (0,1)]
    cols.append([ZERO,ZERO,ZERO,ONE])
    receipts=[]
    for a,b,d in [(1,0,0),(0,1,0),(0,0,1)]:
        target=[(F(x),F(0)) for x in (a,a+b,a+b,a+2*b+d)]
        supplied=[(F(a)+F(2*b,3),F(b,3)),(-F(2*b,3),-F(b,3)),(F(b+d),-F(b))]
        co,ops=solve(cols,target)
        assert co==supplied
        receipts.append({'formal_basis':(a,b,d),'encabulator_operations':ops,'exact':True})
    return receipts


def product_terms(lists):
    result={():ONE}
    for terms in lists:
        result={a+b:mul(c,d) for a,c in result.items() for b,d in terms.items()}
    return result


def family(sizes,refine=True):
    blocks=[primitive(n) for n in sizes]
    accum=defaultdict(lambda:ZERO)
    def insert(lists,factor):
        if factor==ZERO:return
        for word,value in product_terms(lists).items():
            accum[word]=add(accum[word],mul(value,factor))
    for k in range(3):
        insert([phase_terms(b,k) for b in blocks],(F(1,3),F(0)))
    assert 1 in sizes and len(sizes)>=2
    first=sizes.index(1)
    second=min((i for i in range(len(sizes)) if i!=first),key=lambda i:blocks[i]['cost'])
    selected=[first,second]
    rest=[i for i in range(len(sizes)) if i not in selected]
    y=[{(3,)*b['size']:b['scalar']} for b in blocks]
    z=[[phase_terms(b,k) for b in blocks] for k in range(3)]
    replaced_fibers=0
    for mask in range(1<<len(rest)):
        dropped={rest[j] for j in range(len(rest)) if mask>>j&1}
        u=len(dropped)
        base=[y[i] if i in dropped else z[0][i] for i in range(len(sizes))]
        if refine and u>=3:
            co=local_coefficients(u)
            for k,coeff in [(0,co[0]),(1,co[1]),(3,co[2])]:
                terms=list(base)
                for i in selected:terms[i]=y[i] if k==3 else z[k][i]
                insert(terms,coeff)
            replaced_fibers+=math.prod(blocks[i]['cost'] for i in rest if i not in dropped)
        else:
            for local_mask in range(4):
                terms=list(base)
                for j,i in enumerate(selected):terms[i]=y[i] if local_mask>>j&1 else z[0][i]
                insert(terms,(F(c(u+local_mask.bit_count())),F(0)))
    accum={a:v for a,v in accum.items() if v!=ZERO}
    den=math.lcm(*(x.denominator for v in accum.values() for x in v))
    return {'schema':'norrell-product-witness/v1','source':'One fixed singleton-assisted macro-fiber refinement of ternary phase averaging',
            'copies':sum(sizes),'block_sizes':sizes,'refined_macro_indices':selected,'denominator':den,
            'atom_order':['P0','P1','P2','B'],'coefficient_ring':'Z[omega], omega^2+omega+1=0',
            'rank_bound':len(accum),'conditional_fibers_replaced':replaced_fibers,
            'terms':[[[int(v[0]*den),int(v[1]*den)],list(a)] for a,v in sorted(accum.items())]}


def check_binary(witness):
    """Independent integer expansion in all 2^m A/B coefficients."""
    n=witness['copies'];acc=[[0,0] for _ in range(1<<n)]
    wi=((1,0),(0,1),(-1,-1))
    def imul(x,y):
        a,b=x;d,e=y;return (a*d-b*e,a*e+b*d-b*e)
    for coeff,word in witness['terms']:
        expanded=[(0,tuple(coeff))]
        for atom in word:
            expanded=[(i*2+1,v) for i,v in expanded] if atom==3 else [(i*2+j,v if j==0 else imul(v,wi[atom])) for i,v in expanded for j in (0,1)]
        for i,v in expanded:acc[i][0]+=v[0];acc[i][1]+=v[1]
    assert acc[0]==[witness['denominator'],0]
    assert all(v==[0,0] for v in acc[1:])
    return {'all_binary_tensor_coefficients':len(acc),'integer_exact':True}


def main():
    start=time.process_time();formal=formal_check();receipts=[]
    cases=[[3,3,3,1,1],[3,3,3,2,1],[3,3,3,3,1],[3,3,3,3,3,1],[3,3,3,3,3,3,1]]
    for sizes in cases:
        w=family(sizes)
        path=HERE/f'N-m{w["copies"]}-fiber-upper-{w["rank_bound"]}.json'
        path.write_text(json.dumps(w,separators=(',',':'))+'\n')
        check=check_binary(w) if w['copies']<=13 else {'structural_certificate':'three formal basis identities + all primitive identities + Boolean Mobius identity'}
        rec={k:v for k,v in w.items() if k!='terms'}
        rec.update(check);rec['witness']=path.name;rec['sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
        receipts.append(rec)
        print({k:rec[k] for k in ['copies','rank_bound','conditional_fibers_replaced','witness']},flush=True)
    result={'formal_encabulator_checks':formal,'encabulator_operations':sum(x['encabulator_operations'] for x in formal),
            'witnesses':receipts,'cpu_seconds':time.process_time()-start,
            'scope':'One fixed pair of macro blocks, at least one singleton. Exact constructive upper bounds; no claim of global optimality.'}
    (HERE/'fiber_refinement_results.json').write_text(json.dumps(result,indent=2)+'\n')
if __name__=='__main__':main()
