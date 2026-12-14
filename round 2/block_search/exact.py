"""Pinned Encabulator arithmetic and exact Q(omega) helpers."""
from pathlib import Path
from fractions import Fraction as F
import os,sys,hashlib

ROOT=Path(__file__).resolve().parents[2]
_here=Path(__file__).resolve().parent
_roots=[Path(os.environ['ENCABULATOR_ROOT'])] if os.environ.get('ENCABULATOR_ROOT') else [p/leaf for p in (_here.parent,_here.parent.parent) for leaf in ('encabulator','vendor/encabulator','upstream/encabulator')]
REPO=next((p for p in _roots if (p/'companions/discovery/discover.py').is_file()),None)
if REPO is None:
 raise RuntimeError('Set ENCABULATOR_ROOT to the pinned Encabulator checkout, or place it under encabulator/, vendor/encabulator/, or upstream/encabulator/ beside this work directory.')
source=REPO/"companions/discovery/discover.py"
assert hashlib.sha256(source.read_bytes()).hexdigest()=="163c05ac8d31b93261c0d9a2c884bd989cb9e1061d59d590e65302efd8429399"
sys.path.insert(0,str(source.parent))
from discover import ObservationFactor,Work
W=((F(1),F(0)),(F(0),F(1)),(F(-1),F(-1)))
ZERO=(F(0),F(0));ONE=W[0]
def add(x,y):return x[0]+y[0],x[1]+y[1]
def neg(x):return -x[0],-x[1]
def mul(x,y):
 a,b=x;c,d=y
 return a*c-b*d,a*d+b*c-b*d
def scale(s,x):return s*x[0],s*x[1]
def tensor(vecs):
 v=[ONE]
 for vv in vecs:v=[mul(x,y) for x in v for y in vv]
 return v
def solve(columns,target):
 n=len(columns);rr=[];rhs=[]
 for i in range(len(target)):
  rr.append([F(v[i][0]) for v in columns]+[F(-v[i][1]) for v in columns]);rhs.append(F(target[i][0]))
  rr.append([F(v[i][1]) for v in columns]+[F(v[i][0]-v[i][1]) for v in columns]);rhs.append(F(target[i][1]))
 work=Work(10**8,4096);fac=ObservationFactor(rr,rhs,2*n,work)
 if fac.obstruction is not None:
  left=fac.solve()["left"]
  assert all(sum(a*b for a,b in zip(left,col))==0 for col in zip(*rr))
  assert sum(a*b for a,b in zip(left,rhs))!=0
  return None,work.operations
 co=[(fac.point[j],fac.point[j+n]) for j in range(n)]
 for i,t in enumerate(target):
  val=ZERO
  for c,v in zip(co,columns):val=add(val,mul(c,v[i]))
  assert val==t
 return co,work.operations
def serial(x):
 if isinstance(x,F):return str(x)
 if isinstance(x,(tuple,list)):return [serial(z) for z in x]
 if isinstance(x,dict):return {k:serial(v) for k,v in x.items()}
 return x
