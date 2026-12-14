from code_phase_search import *
def main(cap=15,max_triples=28,max_singles=4):
 start=time.time();best=[];patterns=[];best_by_m={};N=cap+max_singles+1
 powers=[]
 for w in W:
  x=(w[0]-1,w[1]);p=[(1,0)]
  for i in range(N-1):p.append(mul(p[-1],x))
  powers.append(p)
 B=np.array([[comb(n,r)*3**(n-r) if r<=n else 0 for r in range(N)] for n in range(N)],dtype=np.int64)
 # Higher-index overflow cannot enter lower-index output due to triangular transforms.
 # Only total block counts <=31 admitted; their exact bound fits signed int64.
 for a,b in product([1,2],repeat=2):
  cols=[(1,0),(0,1),(a,a),(b,2*b%3)]
  F=np.zeros([N]*4,dtype=np.int64)
  for rs in product(range(N),repeat=4):F[rs]=phase_c(rs,cols,powers)!=0
  R=F
  for axis in range(4):R=np.moveaxis(np.tensordot(B,R,axes=(1,axis)),0,axis)
  ts=np.indices((cap+1,)*4);T=ts.sum(axis=0)
  outer=np.array([3**(int(t)+2) if t<=31 else 0 for t in T.ravel()],dtype=np.int64).reshape(T.shape)
  candidates=0;top=[]
  for ss in product(range(max_singles+1),repeat=4):
   S=sum(ss)
   if S>max_singles:continue
   diff=R
   for axis,degree in enumerate(ss):
    for _ in range(degree):
     sl0=[slice(None)]*4;sl1=sl0.copy();sl0[axis]=slice(None,-1);sl1[axis]=slice(1,None)
     diff=diff[tuple(sl1)]-2*diff[tuple(sl0)]
   corr=diff[(slice(0,cap+1),)*4]
   rank=corr+outer
   valid=(T+S<=31)&(T<=max_triples)&(T>0)&((ts+np.array(ss)[:,None,None,None,None]>0).sum(axis=0)>=2)
   candidates+=int(valid.sum());gamma=np.full(T.shape,1.)
   np.log(rank,where=valid,out=gamma)
   gamma=np.where(valid,gamma/(np.maximum(3*T+S,1)*log(3)),1)
   idx=np.unravel_index(gamma.argmin(),gamma.shape)
   for m0 in range(1,3*max_triples+S+1):
    mask=valid & (3*T+S==m0)
    if not mask.any():continue
    masked=np.where(mask,rank,np.iinfo(np.int64).max); ii=np.unravel_index(masked.argmin(),masked.shape);rr=int(rank[ii])
    if m0 not in best_by_m or rr<best_by_m[m0]['rank_bound']:
     best_by_m[m0]={'columns':cols,'triples':tuple(map(int,ii)),'singles':ss,'copies':m0,'rank_bound':rr}
   top.append({'columns':cols,'triples':tuple(map(int,idx)),'singles':ss,'copies':int(3*T[idx]+S),'rank_bound':int(rank[idx]),'gamma':float(gamma[idx])})
  top.sort(key=lambda e:e['gamma']);best.extend(top[:10]);patterns.append({'columns':cols,'candidates':candidates,'best':top[0]});print('BEST',top[0],flush=True)
 best.sort(key=lambda e:e['gamma'])
 out={'scope':'rank-2 ternary character projectors, four oriented projective directions, mixed triple/single blocks','cap_triples_per_direction':cap,'max_triples':max_triples,'max_singles':max_singles,'max_total_blocks':31,'candidate_count':sum(x['candidates'] for x in patterns),'patterns':patterns,'best_by_copies':best_by_m,'best':best[0],'top':best[:30],'elapsed_seconds':time.time()-start}
 (OUT/'rank2_mixed_results.json').write_text(json.dumps(out,indent=2)+'\n');print('COUNT',out['candidate_count'],'SECONDS',out['elapsed_seconds'])
if __name__=='__main__':main()
