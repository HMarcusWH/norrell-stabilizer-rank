"""Independent exact subset-cube replay of selected ternary projector counts.

This uses Python integers throughout and imports neither search script, NumPy,
the supplied Hunt verifier, nor the Encabulator. It verifies a compact symbolic
product construction; the millions of product terms need not be materialized.
The local one- and three-copy blocks are independently checked in
nested_witness.py and in ../sparse_search/verify_mixed_witnesses.py.
"""
from collections import Counter
from itertools import product
from pathlib import Path
import hashlib
import json
import math

OUT = Path(__file__).resolve().parent
W = ((1, 0), (0, 1), (-1, -1))


def emul(x, y):
    a, b = x
    c, d = y
    return a*c-b*d, a*d+b*c-b*d


def fourier_coefficient(mask, columns):
    if not mask:
        return 0
    acc = [0, 0]
    for z in product(range(3), repeat=2):
        term = (1, 0)
        for i, h in enumerate(columns):
            if mask >> i & 1:
                w = W[(z[0]*h[0]+z[1]*h[1]) % 3]
                term = emul(term, (w[0]-1, w[1]))
        acc[0] += term[0]
        acc[1] += term[1]
    assert acc[1] == 0 and acc[0] % 9 == 0
    return (-1)**mask.bit_count()-acc[0]//9


def verify_case(triples, singles, oriented_columns, expected):
    columns, sizes, costs = [], [], []
    for h, t, s in zip(oriented_columns, triples, singles):
        columns.extend([h] * (t+s))
        sizes.extend([3] * t + [1] * s)
        costs.extend([3] * t + [1] * s)
    n = len(columns)
    assert any((h[0]*g[1]-h[1]*g[0]) % 3 for h in columns for g in columns)
    zero = []
    for mask in range(1 << n):
        syndrome = [0, 0]
        for i, h in enumerate(columns):
            if mask >> i & 1:
                syndrome[0] += h[0]
                syndrome[1] += h[1]
        zero.append(int(all(v % 3 == 0 for v in syndrome)))
    # Boolean Mobius inversion of delta_empty - kernel_indicator.
    c = [int(mask == 0)-zero[mask] for mask in range(1 << n)]
    for i in range(n):
        for mask in range(1 << n):
            if mask >> i & 1:
                c[mask] -= c[mask ^ (1 << i)]
    assert c == [fourier_coefficient(mask, columns) for mask in range(1 << n)]
    recovered = c.copy()
    for i in range(n):
        for mask in range(1 << n):
            if mask >> i & 1:
                recovered[mask] += recovered[mask ^ (1 << i)]
    assert all(z+r == int(mask == 0) for mask, (z, r) in enumerate(zip(zero, recovered)))
    outer = 9*math.prod(costs)
    correction = sum(math.prod(cost for i, cost in enumerate(costs) if not (mask >> i & 1))
                     for mask, coefficient in enumerate(c) if coefficient)
    assert outer+correction == expected
    # Every correction has a different B-block support. Every three-copy
    # local term is (P_u,P_u,P_{u+k}), which recovers u and k; H has rank two,
    # so every outer term also recovers z. Thus all terms are distinct,
    # with nonzero coefficients; no cancellations are omitted from this count.
    histogram = Counter(c)
    result = {
        'schema': 'norrell-rank2-compact-construction/v1',
        'columns': columns,
        'block_sizes': sizes,
        'block_costs': costs,
        'triples_per_direction': triples,
        'singles_per_direction': singles,
        'oriented_directions': oriented_columns,
        'copies': sum(sizes),
        'phase_rank': 2,
        'phase_terms': 9,
        'outer_product_terms': outer,
        'correction_product_terms': correction,
        'distinct_nonzero_product_terms': expected,
        'all_formal_coefficients_checked': 1 << n,
        'integer_coefficient_histogram': dict(sorted(histogram.items())),
        'nonzero_corrections': [[mask, coefficient] for mask, coefficient in enumerate(c) if coefficient],
        'common_denominator_exponent': 2+sum(triples),
        'local_rule': 'size1: Z(k)=P(k); size3: Z(k)=sum_u P(u)P(u)P(u+k)/3; Y=B^size',
        'outer_rule': 'sum_z tensor_i Z_i(dot(z,h_i)) / 9',
        'correction_rule': 'sum_T c(T) tensor_{i notin T} Z_i(0) tensor_{i in T} B^size_i',
        'atom_definition': 'A=(1,1,-2); B=(-1,-1,-1); P(k)=A+omega^k*B; omega^2+omega+1=0',
        'verification': 'Every formal X/Y monomial checked by independent Mobius/zeta and Eisenstein Fourier arithmetic. Local blocks verified separately. This file is not a Lean theorem.'
    }
    path = OUT/f'N-m{sum(sizes)}-rank2-upper-{expected}-compact.json'
    path.write_text(json.dumps(result, indent=2)+'\n')
    return {k: v for k, v in result.items() if k != 'nonzero_corrections'} | {
        'certificate': path.name,
        'sha256': hashlib.sha256(path.read_bytes()).hexdigest()
    }


def main():
    columns = [(1, 0), (0, 1), (1, 1), (1, 2)]
    cases = [([2, 4, 0, 0], [0, 0, 0, 2], 8203),
             ([0, 4, 4, 3], [0, 0, 0, 0], 2383468),
             ([0, 4, 5, 3], [0, 0, 0, 0], 8884333)]
    results = [verify_case(t, s, columns, rank) for t, s, rank in cases]
    comparisons = []
    for name in ['rank2_mixed_results.json', 'nested_block_results.json', 'rank2_pair_results.json']:
        data = json.loads((OUT/name).read_text())
        minima = data['best_by_copies']
        for m, info in minima.items():
            # Compare log_3(rank)/m to log_3(10552)/21 without floating point.
            assert info['rank_bound']**21 >= 10552**int(m)
        comparisons.append({'search': name, 'copy_counts_checked': len(minima),
                            'comparison': 'rank_bound^21 >= 10552^copies for every per-copy minimum',
                            'exponent_improvements': 0})
    receipt = {'cases': results, 'exact_exponent_comparisons': comparisons,
               'arithmetic': 'unbounded Python integers; complete subset-cube checks'}
    (OUT/'rank2_certificate_receipts.json').write_text(json.dumps(receipt, indent=2)+'\n')
    print(json.dumps(receipt, indent=2))


if __name__ == '__main__':
    main()
