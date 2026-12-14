"""Bounded rank-two extension allowing the exact two-term twisted pair.

No language-model calls; exact Eisenstein support and integer term counting.
The generic count can overcount coincident outer words, so it remains an
upper bound. Selected minima are compared to Hunt by exact integer powers.
"""
from code_phase_search import *


def finite_difference(arr, spec, offset):
    for axis, degree in enumerate(spec):
        for _ in range(degree):
            low = [slice(None)]*4
            high = low.copy()
            low[axis] = slice(None, -1)
            high[axis] = slice(1, None)
            arr = arr[tuple(high)]-offset*arr[tuple(low)]
    return arr


def main(cap=10, max_triples=24, max_pairs=2, max_singles=2):
    start = time.time()
    N = cap+max_pairs+max_singles+1
    powers = []
    for w in W:
        vals = [(1, 0)]
        for _ in range(N-1):
            vals.append(mul(vals[-1], (w[0]-1, w[1])))
        powers.append(vals)
    B = np.array([[comb(n, r)*3**(n-r) if r <= n else 0 for r in range(N)]
                  for n in range(N)], dtype=np.int64)
    ts = np.indices((cap+1,)*4)
    T = ts.sum(axis=0)
    base_outer = np.array([3**(int(t)+2) if t <= 28 else 0 for t in T.ravel()],
                          dtype=np.int64).reshape(T.shape)
    pairs = [p for p in product(range(max_pairs+1), repeat=4) if sum(p) <= max_pairs]
    singles = [s for s in product(range(max_singles+1), repeat=4) if sum(s) <= max_singles]
    best_by_m, pattern_results = {}, []
    triples_groups = [np.flatnonzero(T.ravel() == t) for t in range(max_triples+1)]
    for a, b in product([1, 2], repeat=2):
        cols = [(1, 0), (0, 1), (a, a), (b, 2*b % 3)]
        F = np.zeros([N]*4, dtype=np.int64)
        for rs in product(range(N), repeat=4):
            F[rs] = phase_c(rs, cols, powers) != 0
        R = F
        for axis in range(4):
            R = np.moveaxis(np.tensordot(B, R, axes=(1, axis)), 0, axis)
        candidates = 0
        best = None
        for pp in pairs:
            P = sum(pp)
            pair_R = finite_difference(R, pp, 1)
            for ss in singles:
                S = sum(ss)
                mixed_R = finite_difference(pair_R, ss, 2)
                rank = mixed_R[(slice(0, cap+1),)*4]+base_outer*2**P
                occupied = (ts+np.array(pp)[:, None, None, None, None]
                            +np.array(ss)[:, None, None, None, None] > 0).sum(axis=0)
                valid = (T <= max_triples) & (T > 0) & (occupied >= 2)
                candidates += int(valid.sum())
                flattened = np.where(valid, rank, np.iinfo(np.int64).max).ravel()
                for t in range(1, max_triples+1):
                    idxs = triples_groups[t]
                    j = idxs[flattened[idxs].argmin()]
                    rr = int(flattened[j])
                    if rr == np.iinfo(np.int64).max:
                        continue
                    ii = tuple(map(int, np.unravel_index(j, T.shape)))
                    m = 3*t+2*P+S
                    item = {'columns': cols, 'triples': ii, 'pairs': pp,
                            'singles': ss, 'copies': m, 'rank_bound': rr,
                            'gamma': log(rr, 3)/m}
                    if m not in best_by_m or rr < best_by_m[m]['rank_bound']:
                        best_by_m[m] = item
                    if best is None or item['gamma'] < best['gamma']:
                        best = item
        pattern_results.append({'columns': cols, 'candidates': candidates, 'best': best})
        print('PATTERN', a, b, candidates, best, flush=True)
    for m, info in best_by_m.items():
        assert info['rank_bound']**21 >= 10552**m
    out = {'scope': 'Rank-two oriented projective columns, one to 24 triples, at most two pairs and two singles; one orientation per direction; generic upper counts without deduplication',
           'cap_triples_per_direction': cap, 'max_triples': max_triples,
           'max_pairs': max_pairs, 'max_singles': max_singles,
           'max_total_blocks': max_triples+max_pairs+max_singles,
           'candidate_count': sum(p['candidates'] for p in pattern_results),
           'patterns': pattern_results, 'best_by_copies': best_by_m,
           'best': min(best_by_m.values(), key=lambda x: x['gamma']),
           'exact_exponent_check': 'For every per-copy minimum, rank_bound^21 >= 10552^copies',
           'elapsed_seconds': time.time()-start}
    (OUT/'rank2_pair_results.json').write_text(json.dumps(out, indent=2)+'\n')
    print('COUNT', out['candidate_count'], 'SECONDS', out['elapsed_seconds'])


if __name__ == '__main__':
    main()
