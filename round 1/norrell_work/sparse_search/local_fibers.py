#!/usr/bin/env python3
"""Inventory every <=3-coordinate fiber of Hunt's 10,552-term m=21 witness.

A fiber fixes the *atom word* outside the selected coordinates. This is a
restricted local rewrite experiment; it does not permit cancellations between
different outside words and is not a global rank lower bound.
"""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from pathlib import Path
import hashlib, importlib.util, json, os, time

HERE = Path(__file__).resolve().parent
ARCHIVE = Path(os.environ.get('NORRELL_ARCHIVE', str(HERE.parents[1]/'inputs/norrell-product-stabilizer-rank-v1')))
SOURCE = ARCHIVE/'verify/verify_norrell_product_family.py'
spec = importlib.util.spec_from_file_location('hunt_for_fiber_inventory', SOURCE)
h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
W = ((1,0),(0,1),(-1,-1))
def mul(x,y): return x[0]*y[0]-x[1]*y[1], x[0]*y[1]+x[1]*y[0]-x[1]*y[1]
def local_sum(fiber):
    out = []
    for bits in product(range(2), repeat=3):
        z = (0,0)
        for coefficient, word in fiber:
            v = (coefficient,0)
            for atom, bit in zip(word,bits):
                factor = ((0,0) if atom == 3 else (1,0)) if bit == 0 else ((1,0) if atom == 3 else W[atom])
                v = mul(v,factor)
            z = (z[0]+v[0],z[1]+v[1])
        out.append(z)
    return out

def main():
    start = time.monotonic()
    terms = h.generate_family_terms(7,0)
    assert len(terms) == 10552 == len({word for _,word in terms})
    assert all(c for c,_ in terms)
    histograms, exceptional = {}, []
    for size in (1,2,3):
        max_sizes = Counter()
        for chosen in combinations(range(21),size):
            outside = tuple(i for i in range(21) if i not in chosen)
            counts = Counter(tuple(word[i] for i in outside) for _,word in terms)
            largest = max(counts.values()); max_sizes[largest] += 1
            if largest > 1:
                exceptional.append({'coordinates':chosen,'fiber_size_histogram':dict(sorted(Counter(counts.values()).items()))})
        histograms[size] = dict(sorted(max_sizes.items()))
        print('Coordinate count',size,'maximum-fiber histogram',dict(max_sizes),flush=True)
    natural = []
    for block in range(7):
        chosen = tuple(range(3*block,3*block+3))
        outside = tuple(i for i in range(21) if i not in chosen)
        fibers = defaultdict(list)
        for coefficient,word in terms:
            fibers[tuple(word[i] for i in outside)].append((coefficient,tuple(word[i] for i in chosen)))
        ratios = Counter(); phases = Counter()
        for fiber in fibers.values():
            if len(fiber) not in (3,4): continue
            v = local_sum(fiber)
            assert all(x == (0,0) for x in v[1:-1])
            assert v[0][1] == 0 and v[0][0] != 0
            ratio = (Fraction(v[-1][0],v[0][0]),Fraction(v[-1][1],v[0][0]))
            if len(fiber) == 4:
                assert ratio[1] == 0
                ratios[str(ratio[0])] += 1
            else:
                assert ratio in W
                phases[W.index(ratio)] += 1
        assert ratios == {'-3':540,'-3/2':135,'-9/10':18,'-9/19':1}
        assert phases == {0:729,1:729,2:729}
        natural.append({'coordinates':chosen,'four_term_lambda_counts':dict(ratios),'three_term_phase_counts':dict(phases)})
    result = {'source_sha256':hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
              'terms':10552,'copies':21,'coordinate_subsets_checked':21+210+1330,
              'maximum_fiber_size_histogram':histograms,'nontrivial_coordinate_subsets':exceptional,
              'natural_triple_blocks':natural,
              'conclusion':'No term-saving replacement of an individual fixed-outside-atom-word fiber on at most three coordinates, using the same four local atoms. The three-term dictionary lemma certifies minimality of each size-three or size-four fiber. This does not exclude moves coupling distinct outside words, larger coordinate sets, or other stabilizer atoms.',
              'elapsed_seconds':time.monotonic()-start}
    (HERE/'local_fiber_results.json').write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__ == '__main__': main()
