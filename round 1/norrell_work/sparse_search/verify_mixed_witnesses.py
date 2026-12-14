#!/usr/bin/env python3
"""Independent exact audit of mixed-block Norrell witnesses.

This program does not import the mixed-block generator or Hunt verifier. It
rebuilds the primitive identities, checks them using Encabulator's rational
ObservationFactor, proves the formal multilinear composition identity, and
compares the entire generated coefficient map with each supplied witness.
It also solves the m=7 witness from its support alone and directly evaluates
all 3^7 physical coordinates. No floating point arithmetic is used.
"""
from collections import defaultdict
from fractions import Fraction as F
from itertools import product, combinations
from pathlib import Path
import hashlib, json, math, os, sys, time
from encabulator_binding import ObservationFactor, Work, provenance

HERE = Path(__file__).resolve().parent
WITNESSES = Path(os.environ.get('NORRELL_WITNESSES', str(HERE.parent/'phase_search')))

W = ((1, 0), (0, 1), (-1, -1))
ZERO, ONE = (0, 0), (1, 0)
def add(x, y): return x[0]+y[0], x[1]+y[1]
def mul(x, y): return x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0]-x[1]*y[1]
def scale(s, x): return s*x[0], s*x[1]

def primitive(size, k):
    """Independent formulas for D*(A^size + y*omega^k B^size)."""
    k %= 3
    if size == 1: return 1, 1, [((1, 0), (k,))]
    if size == 2:
        return 3, -1, [((1, -1), ((1+2*k)%3,)*2), ((2, 1), ((2+2*k)%3,)*2)]
    if size == 3:
        return 3, 1, [((1, 0), (u, u, (u+k)%3)) for u in range(3)]
    if size == 4:
        return 3, -4, ([((1, 0), ((u+k)%3,)*4) for u in range(3)] +
                       [((-3, 0), tuple(k if i == j else 3 for i in range(4))) for j in range(4)])
    if size == 5:
        return 9, 1, [((1, 0), (v, v, (v+u)%3, u, (u+k)%3)) for u, v in product(range(3), repeat=2)]
    if size == 7:
        return 27, 1, [((1, 0), (v, v, (v+u)%3, z, z, (z+u)%3, (u+k)%3))
                       for u, v, z in product(range(3), repeat=3)]
    raise ValueError(size)

def ab_vector(word):
    """Exact tensor column in the ordered (A,B) basis at each coordinate."""
    out = [ONE]
    for atom in word:
        a, b = (ZERO, ONE) if atom == 3 else (ONE, W[atom])
        out = [mul(x, y) for x in out for y in (a, b)]
    return out

def solve_from_support(terms, target, denominator):
    n = len(terms)
    cols = [ab_vector(word) for _, word in terms]
    rows, rhs = [], []
    for i, t in enumerate(target):
        rows.append([F(v[i][0]) for v in cols] + [F(-v[i][1]) for v in cols])
        rhs.append(F(t[0]))
        rows.append([F(v[i][1]) for v in cols] + [F(v[i][0]-v[i][1]) for v in cols])
        rhs.append(F(t[1]))
    work = Work(10**9, 16384)
    fac = ObservationFactor(rows, rhs, 2*n, work)
    assert fac.obstruction is None
    known = [F(c[0], denominator) for c, _ in terms] + [F(c[1], denominator) for c, _ in terms]
    assert all(sum(x*y for x,y in zip(row,known)) == b for row,b in zip(rows,rhs))
    assert all(sum(x*y for x,y in zip(row,fac.point)) == b for row,b in zip(rows,rhs))
    if len(fac.pivots) == 2*n:
        assert fac.point == known
    return {'complex_columns': n, 'rational_rows': len(rows), 'rational_rank': len(fac.pivots),
            'encabulator_operations': work.operations, 'given_coefficients_exact': True,
            'support_solution_unique': len(fac.pivots) == 2*n}

def check_primitives():
    out = []
    for size in (1, 2, 3, 4, 5, 7):
        for k in range(3):
            d, y, terms = primitive(size, k)
            target = [ZERO]*(2**size)
            target[0], target[-1] = ONE, scale(y, W[k])
            r = solve_from_support(terms, target, d)
            r.update(size=size, phase=k, denominator=d, B_multiplier=y)
            out.append(r)
    return out

def c(u):
    # Closed exact binomial expression, not a call to the original verifier.
    return -sum(math.comb(u, r)*(-1)**(u-r) for r in range(3,u+1,3))

def prove_multilinear(n):
    """Check every coefficient of arbitrary formal X_i,Y_i by expansion."""
    acc = [ZERO]*(2**n)
    for phase in range(3):
        for mask in range(2**n):
            acc[mask] = add(acc[mask], W[(phase*mask.bit_count())%3])
    # Three times the target identity; no division is needed.
    for count in range(3, n+1):
        for inds in combinations(range(n), count):
            mandatory = sum(1<<i for i in inds)
            for mask in range(2**n):
                if mask & mandatory == mandatory:
                    acc[mask] = add(acc[mask], (3*c(count), 0))
    assert acc == [(3,0)]+[ZERO]*(2**n-1)
    return {'blocks': n, 'formal_monomials_checked': 2**n, 'identity_exact': True}

def reconstructed_map(sizes):
    """Expand a fresh derivation with rational coefficients, then clear D."""
    out = defaultdict(lambda: ZERO)
    def accumulate(local, prefactor):
        for chosen in product(*local):
            coef, word = prefactor, ()
            for cc, ww in chosen:
                coef, word = mul(coef, cc), word+ww
            out[word] = add(out[word], coef)
    for k in range(3):
        local = []
        for s in sizes:
            d, _, terms = primitive(s, k)
            local.append([((F(co[0], d), F(co[1], d)), word) for co, word in terms])
        accumulate(local, (F(1,3), F(0)))
    for count in range(3, len(sizes)+1):
        for inds in combinations(range(len(sizes)), count):
            local, inds = [], set(inds)
            for i, s in enumerate(sizes):
                d, y, terms = primitive(s, 0)
                if i in inds: local.append([((y,0), (3,)*s)])
                else: local.append([((F(co[0],d), F(co[1],d)), word) for co,word in terms])
            accumulate(local, (c(count),0))
    return {word:coef for word,coef in out.items() if coef != ZERO}

def direct_physical_check(terms, denominator, m):
    A = ((1,0), (1,0), (-2,0)); B = ((-1,0),)*3
    atoms = tuple(tuple(add(a,mul(w,b)) for a,b in zip(A,B)) for w in W) + (B,)
    for coordinate in product(range(3), repeat=m):
        total = ZERO
        for co, word in terms:
            z = tuple(co)
            for atom, x in zip(word, coordinate): z = mul(z, atoms[atom][x])
            total = add(total, z)
        assert total == (denominator*(-2)**coordinate.count(2),0)
    return 3**m

def main():
    start = time.monotonic()
    local = check_primitives()
    print('Independent primitive exact solves:', len(local), flush=True)
    results = []
    for m in (4, 7, 12, 17, 20, 23):
        matches = list(WITNESSES.glob(f'N-m{m}-mixed-upper-*.json'))
        assert len(matches) == 1, matches
        path = matches[0]; raw = path.read_bytes(); w = json.loads(raw)
        terms = [(tuple(co),tuple(word)) for co,word in w['terms']]
        d = w['denominator']
        assert len(terms) == w['rank_bound'] == len(set(word for _,word in terms))
        assert all(co != ZERO and len(word) == m and all(a in range(4) for a in word) for co,word in terms)
        actual = {word:(F(co[0],d),F(co[1],d)) for co,word in terms}
        rebuilt = reconstructed_map(w['block_sizes'])
        assert actual == rebuilt
        record = {'copies':m,'witness':path.name,'sha256':hashlib.sha256(raw).hexdigest(),
                  'terms':len(terms),'denominator':d,'entire_coefficient_map_reconstructed':True,
                  'formal_composition_proof':prove_multilinear(len(w['block_sizes'])),
                  'all_primitive_identities_certified':True}
        if m <= 7:
            record['encabulator_support_solve'] = solve_from_support(terms, [ONE]+[ZERO]*(2**m-1), d)
            record['independent_physical_coordinates_checked'] = direct_physical_check(terms,d,m)
        results.append(record)
        print('Independent witness exact proof:', m, len(terms), flush=True)
    report = {**provenance(),
              'coefficient_field':'Q(omega), represented by two rational coordinates, omega^2+omega+1=0',
              'primitive_checks':local,'witness_checks':results,'elapsed_seconds':time.monotonic()-start,
              'scope':'Exact product-stabilizer upper-bound witnesses. Larger cases proved by all local tensor coordinates, complete formal multilinear composition, and exact comparison of every witness coefficient. No probabilistic probes are used in this audit. No Lean compilation is claimed.'}
    (HERE/'mixed_witness_independent_results.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({'witnesses':[(r['copies'],r['terms']) for r in results],
                      'elapsed_seconds':report['elapsed_seconds']},indent=2))

if __name__ == '__main__': main()
