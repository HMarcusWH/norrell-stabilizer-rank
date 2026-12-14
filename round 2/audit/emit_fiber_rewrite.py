#!/usr/bin/env python3
"""Derive the three exact macro-basis solves with Encabulator; emit Lean."""
import argparse
from fractions import Fraction as Q
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parent
PIN='163c05ac8d31b93261c0d9a2c884bd989cb9e1061d59d590e65302efd8429399'

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def expr(weights):
    return ' + '.join(f'({int(w)}) * {v}' for w,v in zip(weights,('a','b','d')) if w) or '0'

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--encabulator-root',type=Path,default=Path(os.environ.get('ENCABULATOR_ROOT',ROOT.parent/'vendor/encabulator')))
    ap.add_argument('--lean',default=os.environ.get('LEAN','lean'))
    ap.add_argument('--output',type=Path,default=ROOT/'fiber_rewrite')
    args=ap.parse_args();args.output.mkdir(parents=True,exist_ok=True)
    source=args.encabulator_root/'companions/discovery/discover.py';assert sha(source)==PIN
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location('fiber_rewrite_encabulator',source)
    engine=importlib.util.module_from_spec(spec);sys.modules[spec.name]=engine;spec.loader.exec_module(engine)
    columns=[[(1,0)]*4,[(1,0),(0,1),(0,1),(-1,-1)],[(0,0)]*3+[(1,0)]]
    rows=[]
    for entries in zip(*columns):
        rows.append([Q(a) for a,b in entries]+[Q(-b) for a,b in entries])
        rows.append([Q(b) for a,b in entries]+[Q(a-b) for a,b in entries])
    work=engine.Work(1000000,4096);basis=[]
    for a,b,d in [(1,0,0),(0,1,0),(0,0,1)]:
        rhs=[Q(x) for v in (a,a+b,a+b,a+2*b+d) for x in (3*v,0)]
        factor=engine.ObservationFactor(rows,rhs,6,work)
        assert factor.obstruction is None
        point=factor.point
        assert all(sum(x*y for x,y in zip(row,point))==r for row,r in zip(rows,rhs))
        basis.append([(point[i],point[i+3]) for i in range(3)])
    assert basis==[[(3,0),(0,0),(0,0)],[(2,1),(-2,-1),(3,-3)],[(0,0),(0,0),(3,0)]]
    code=['''-- Programmatically generated from three Encabulator exact basis solves.
-- Denominator-cleared macro coefficient identity; no rank predicate.
import Init
namespace SingletonFiberRewrite
abbrev E := Int × Int
def add (x y : E) : E := (x.1+y.1,x.2+y.2)
def mul (x y : E) : E :=
  (x.1*y.1-x.2*y.2,x.1*y.2+x.2*y.1-x.2*y.2)
''']
    names=['alpha','beta','gamma']
    for j,name in enumerate(names):
        first=expr([b[j][0] for b in basis]);second=expr([b[j][1] for b in basis])
        code.append(f'def {name} (a b d : Int) : E := ({first}, {second})\n')
    targets=['3*a','3*(a+b)','3*(a+b)','3*(a+2*b+d)']
    for j in range(4):
        terms=[f'mul ({name} a b d) ({columns[i][j][0]},{columns[i][j][1]})' for i,name in enumerate(names)]
        code.append(f'def coefficient{j} (a b d : Int) : E := add ({terms[0]}) (add ({terms[1]}) ({terms[2]}))\n')
        code.append(f'theorem coordinate_{j} (a b d : Int) : coefficient{j} a b d = ({targets[j]},0) := by\n'
                    f'  apply Prod.ext <;> simp [coefficient{j},alpha,beta,gamma,add,mul] <;> omega\n')
    code.append('''
def newVector (a b d : Int) : List E :=
  [coefficient0 a b d,coefficient1 a b d,coefficient2 a b d,coefficient3 a b d]
def targetVector (a b d : Int) : List E :=
  [(3*a,0),(3*(a+b),0),(3*(a+b),0),(3*(a+2*b+d),0)]

-- Formal coordinates are [XX, XY, YX, YY].
-- This proves 3*(a Z0Z0+b(Z0Y+YZ0)+d YY)
-- = alpha Z0Z0 + beta Z1Z1 + gamma YY,
-- where Z0=X+Y and Z1=X+omega Y at each of the two macro sites.
theorem macro_rewrite (a b d : Int) : newVector a b d = targetVector a b d := by
  simp only [newVector,targetVector,coordinate_0,coordinate_1,coordinate_2,coordinate_3]

-- An arbitrary outside amplitude multiplies every local coordinate equally.
theorem every_outside_amplitude (outside : E) (a b d : Int) :
    (newVector a b d).map (fun v => mul outside v) =
    (targetVector a b d).map (fun v => mul outside v) := by
  rw [macro_rewrite]

#print axioms coordinate_0
#print axioms coordinate_1
#print axioms coordinate_2
#print axioms coordinate_3
#print axioms macro_rewrite
#print axioms every_outside_amplitude
end SingletonFiberRewrite
''')
    output=args.output/'SingletonFiberRewrite.lean';output.write_text('\n'.join(code))
    result=subprocess.run([args.lean,'-j1',str(output)],text=True,capture_output=True,check=False)
    log=result.stdout+result.stderr;(args.output/'lean_compile.log').write_text(log)
    assert result.returncode==0 and 'sorryAx' not in log and 'Lean.ofReduceBool' not in log,log
    receipt={'status':'pass','generator_sha256':sha(__file__),'encabulator_discover_sha256':PIN,
             'encabulator_operations':work.operations,'lean_source_sha256':sha(output),
             'lean_version':subprocess.check_output([args.lean,'--version'],text=True).strip(),
             'basis_solutions':[[[str(x) for x in coefficient] for coefficient in row] for row in basis],
             'formal_scope':'Generic integer denominator-cleared coefficient-vector identity for all a,b,d and any outside Eisenstein amplitude; no stabilizer-rank or search-optimality theorem',
             'lean_returncode':result.returncode}
    (args.output/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')
    print(json.dumps(receipt,indent=2))

if __name__=='__main__':main()
