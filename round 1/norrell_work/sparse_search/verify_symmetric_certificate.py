#!/usr/bin/env python3
"""Small standard-library certificate for the m=21 full-orbit obstruction.

This verifies the exact integer functional extracted from Encabulator, without
importing Encabulator. See README.md for the short general argument.
"""
from itertools import product
from pathlib import Path
import json, math

L = {0:-705432, 3:2652, 6:-130, 9:24, 12:-12, 15:13}
W = ((1,0),(0,1),(-1,-1))
def mul(x,y): return x[0]*y[0]-x[1]*y[1],x[0]*y[1]+x[1]*y[0]-x[1]*y[1]
def polynomial(counts):
    out = [(1,0)]
    for k in range(3):
        for _ in range(counts[k]):
            nxt = [(0,0)]*(len(out)+1)
            for i,z in enumerate(out):
                t = mul(z,W[k])
                nxt[i] = tuple(a+b for a,b in zip(nxt[i],z))
                nxt[i+1] = tuple(a+b for a,b in zip(nxt[i+1],t))
            out = nxt
    return [(0,0)]*counts[3]+out

def main():
    # L(z^j(1+omega^k*z)^17) = omega^(-k*j) times the integer below.
    binomial_checks = [sum(v*math.comb(17,r-j) for r,v in L.items() if 0<=r-j<=17) for j in range(5)]
    assert binomial_checks == [0]*5
    assert L[0] != 0
    threshold = math.comb(21,5)
    cheap, total, first_nonzero = [], 0, None
    for a in range(22):
        for b in range(22-a):
            for c in range(22-a-b):
                counts = (a,b,c,21-a-b-c); total += 1
                cost = math.factorial(21)//math.prod(math.factorial(n) for n in counts)
                if max(counts) <= 16: assert cost >= threshold
                if cost < threshold:
                    assert max(counts) >= 17
                    p = polynomial(counts)
                    evaluation = tuple(sum(co*p[i][j] for i,co in L.items()) for j in range(2))
                    assert evaluation == (0,0)
                    cheap.append({'counts':counts,'cost':cost})
                elif cost == threshold and first_nonzero is None:
                    p = polynomial(counts)
                    value = tuple(sum(co*p[i][j] for i,co in L.items()) for j in range(2))
                    if value != (0,0): first_nonzero = {'counts':counts,'cost':cost,'functional_value':value}
    assert total == math.comb(24,3) == 2024
    assert len(cheap) == 92
    assert first_nonzero is not None
    result = {'copies':21,'orbit_cost_threshold':threshold,'polynomial_functional':{str(k):v for k,v in L.items()},
              'functional_on_target_one':L[0],'binomial_checks_for_j_0_to_4':binomial_checks,
              'all_orbit_count_tuples_checked':total,'orbits_below_threshold':len(cheap),
              'annihilated_orbits':cheap,'nonannihilated_orbit_at_threshold':first_nonzero,
              'conclusion':'Every equal-coefficient full-permutation-orbit decomposition of A^21 using B,P0,P1,P2 contains at least one orbit of >=20349 distinct product terms. This is only a restricted orbit-ansatz lower bound.'}
    Path(__file__).with_name('symmetric_certificate_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps({k:v for k,v in result.items() if k != 'annihilated_orbits'},indent=2))

if __name__ == '__main__': main()
