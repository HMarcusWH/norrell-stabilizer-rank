-- Programmatically generated from three Encabulator exact basis solves.
-- Denominator-cleared macro coefficient identity; no rank predicate.
import Init
namespace SingletonFiberRewrite
abbrev E := Int × Int
def add (x y : E) : E := (x.1+y.1,x.2+y.2)
def mul (x y : E) : E :=
  (x.1*y.1-x.2*y.2,x.1*y.2+x.2*y.1-x.2*y.2)

def alpha (a b d : Int) : E := ((3) * a + (2) * b, (1) * b)

def beta (a b d : Int) : E := ((-2) * b, (-1) * b)

def gamma (a b d : Int) : E := ((3) * b + (3) * d, (-3) * b)

def coefficient0 (a b d : Int) : E := add (mul (alpha a b d) (1,0)) (add (mul (beta a b d) (1,0)) (mul (gamma a b d) (0,0)))

theorem coordinate_0 (a b d : Int) : coefficient0 a b d = (3*a,0) := by
  apply Prod.ext <;> simp [coefficient0,alpha,beta,gamma,add,mul] <;> omega

def coefficient1 (a b d : Int) : E := add (mul (alpha a b d) (1,0)) (add (mul (beta a b d) (0,1)) (mul (gamma a b d) (0,0)))

theorem coordinate_1 (a b d : Int) : coefficient1 a b d = (3*(a+b),0) := by
  apply Prod.ext <;> simp [coefficient1,alpha,beta,gamma,add,mul] <;> omega

def coefficient2 (a b d : Int) : E := add (mul (alpha a b d) (1,0)) (add (mul (beta a b d) (0,1)) (mul (gamma a b d) (0,0)))

theorem coordinate_2 (a b d : Int) : coefficient2 a b d = (3*(a+b),0) := by
  apply Prod.ext <;> simp [coefficient2,alpha,beta,gamma,add,mul] <;> omega

def coefficient3 (a b d : Int) : E := add (mul (alpha a b d) (1,0)) (add (mul (beta a b d) (-1,-1)) (mul (gamma a b d) (1,0)))

theorem coordinate_3 (a b d : Int) : coefficient3 a b d = (3*(a+2*b+d),0) := by
  apply Prod.ext <;> simp [coefficient3,alpha,beta,gamma,add,mul] <;> omega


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
