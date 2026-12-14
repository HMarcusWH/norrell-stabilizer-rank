#!/usr/bin/env python3
"""Standalone zero-float Z[omega] verifier for the qutrit Norrell product stabilizer family.

Author: Chris Hunt (with AI-harness verification; preprint, not peer reviewed)
Date:   2026-12-08
License: MIT / CC-BY-4.0 (matches companion release bundle)

Requirements: Python 3.9+ standard library only (zero external packages, zero
floating-point arithmetic in any algebraic or inequality proof).

Target basis (matching unitaryfoundation/stabrank `NorrellShared.norrellAmp1`):
    |N> = (|0> + |1> - 2|2>) / sqrt(6) = (1/sqrt(6)) * norA
    norA = (1, 1, -2),   norB = (-1, -1, -1)
    omega = exp(2*pi*i/3), satisfying omega^2 + omega + 1 = 0.
    norP(k) = norA + omega^k * norB   for k in {0, 1, 2}.

Every element of Z[omega] is represented exactly as a pair (a, b) of Python
arbitrary-precision integers meaning a + b * omega.

Usage:
    python3 verify_norrell_product_family.py
    python3 verify_norrell_product_family.py --stabrank-m5 path/to/N-m5-upper-10.json
"""

from __future__ import annotations

import argparse
import itertools
import json
import math
import random
import sys
import time
from typing import Dict, List, Sequence, Tuple

ZW = Tuple[int, int]  # (a, b) represents a + b * omega, omega^2 = -1 - omega

ZERO: ZW = (0, 0)
ONE: ZW = (1, 0)
OMEGA: ZW = (0, 1)
OMEGA2: ZW = (-1, -1)
OMEGA_POWS: Tuple[ZW, ZW, ZW] = (ONE, OMEGA, OMEGA2)


def zadd(x: ZW, y: ZW) -> ZW:
    return (x[0] + y[0], x[1] + y[1])


def zsub(x: ZW, y: ZW) -> ZW:
    return (x[0] - y[0], x[1] - y[1])


def zmul(x: ZW, y: ZW) -> ZW:
    a, b = x
    c, d = y
    bd = b * d
    return (a * c - bd, a * d + b * c - bd)


def zscale(s: int, x: ZW) -> ZW:
    return (s * x[0], s * x[1])


def zpow_omega(e: int) -> ZW:
    return OMEGA_POWS[e % 3]


# Single-qutrit unnormalized target and four single-qutrit stabilizer atoms
NOR_A: Tuple[ZW, ZW, ZW] = ((1, 0), (1, 0), (-2, 0))
NOR_B: Tuple[ZW, ZW, ZW] = ((-1, 0), (-1, 0), (-1, 0))
NOR_P: Tuple[Tuple[ZW, ZW, ZW], ...] = tuple(
    tuple(zadd(NOR_A[x], zmul(zpow_omega(k), NOR_B[x])) for x in range(3))
    for k in range(3)
)

# Atom alphabet indexed by 0..3: 0=norP(0), 1=norP(1), 2=norP(2), 3=norB
ATOMS: Tuple[Tuple[ZW, ZW, ZW], ...] = (NOR_P[0], NOR_P[1], NOR_P[2], NOR_B)
ATOM_NAMES: Tuple[str, ...] = ("norP(0)", "norP(1)", "norP(2)", "norB")

# Canonical F_3 stabilizer parameters (k, x0, W, Q, l, exact Z[omega] scalar)
# matching unitaryfoundation/stabrank `stabVecP 3`:
#   sum_{y in F_3^k} omega^{Q(y) + l.y} |x0 + W y>
ATOM_STAB_PARAMS = {
    0: {"k": 0, "x0": [2], "W": [], "Q": [], "l": [], "scalar": (-3, 0)},
    1: {"k": 1, "x0": [0], "W": [[1]], "Q": [[1]], "l": [2], "scalar": (1, -1)},
    2: {"k": 1, "x0": [0], "W": [[1]], "Q": [[2]], "l": [1], "scalar": (2, 1)},  # 1 - omega^2 = 2 + omega
    3: {"k": 1, "x0": [0], "W": [[1]], "Q": [[0]], "l": [0], "scalar": (-1, 0)},
}


def eval_single_qutrit_stab(param: dict) -> Tuple[ZW, ZW, ZW]:
    """Evaluate scalar * sum_{y in F_3^k} omega^{Q(y)+l.y} |x0 + W y> over Z[omega]."""
    k = param["k"]
    x0 = param["x0"]
    W = param["W"]
    Q = param["Q"]
    ell = param["l"]
    scalar = param["scalar"]
    assert len(x0) == 1 and len(W) == k and len(Q) == k and len(ell) == k
    assert scalar != ZERO, "stabilizer scalar must be nonzero"
    vec: List[ZW] = [ZERO, ZERO, ZERO]
    seen = set()
    for y in itertools.product(range(3), repeat=k):
        x = (x0[0] + sum(y[r] * W[r][0] for r in range(k))) % 3
        assert x not in seen, "W is not injective on F_3^k"
        seen.add(x)
        q = sum(Q[i][j] * y[i] * y[j] for i in range(k) for j in range(i, k))
        lin = sum(ell[i] * y[i] for i in range(k))
        vec[x] = zadd(vec[x], zmul(scalar, zpow_omega(q + lin)))
    return (vec[0], vec[1], vec[2])


def incl_excl_coeff(u: int) -> int:
    """c(u) = - sum_{3 <= k <= u, 3 | k} C(u, k) * (-1)^{u - k}."""
    total = 0
    for k in range(3, u + 1, 3):
        sign = -1 if ((u - k) & 1) else 1
        total += math.comb(u, k) * sign
    return -total


def R_bound(t: int, s: int) -> int:
    """Exact term count R(t, s) of the deduplicated product-stabilizer family."""
    outer = 3 ** (t + 1)
    corr = 0
    for j in range(t + 1):
        for l in range(s + 1):
            if (t - j) + (s - l) >= 3:
                corr += math.comb(t, j) * math.comb(s, l) * (3 ** j)
    return outer + corr


def generate_family_terms(
    t: int, s: int, coeff_override: Dict[int, int] = None
) -> List[Tuple[int, Tuple[int, ...]]]:
    """Return explicit list of (int_coeff, atom_tuple) for 3^{t+1} * norA^{ot (3t+s)}.

    Each entry (c, atoms) represents c * (bigotimes_{i=0}^{m-1} ATOMS[atoms[i]]),
    with cleared integer denominator 3^{t+1}.
    """
    terms: List[Tuple[int, Tuple[int, ...]]] = []
    # Outer sum: k in {0,1,2}, u in {0,1,2}^t, cleared coeff = 1
    for k in range(3):
        single_tail = (k,) * s
        for u_vec in itertools.product(range(3), repeat=t):
            triple_part: List[int] = []
            for u in u_vec:
                triple_part.extend((u, u, (u + k) % 3))
            terms.append((1, tuple(triple_part) + single_tail))

    # Deduplicated correction sum: T subset [t+s] with |T| >= 3
    n = t + s
    for u_card in range(3, n + 1):
        cu = (
            coeff_override[u_card]
            if (coeff_override is not None and u_card in coeff_override)
            else incl_excl_coeff(u_card)
        )
        for T_tuple in itertools.combinations(range(n), u_card):
            T = set(T_tuple)
            surviving_triples = [i for i in range(t) if i not in T]
            j = len(surviving_triples)
            cleared_c = cu * (3 ** (t + 1 - j))
            single_tail_list = [3 if (t + r) in T else 0 for r in range(s)]
            single_tail = tuple(single_tail_list)
            for u_vec in itertools.product(range(3), repeat=j):
                u_iter = iter(u_vec)
                triple_part = []
                for i in range(t):
                    if i in T:
                        triple_part.extend((3, 3, 3))
                    else:
                        u = next(u_iter)
                        triple_part.extend((u, u, u))
                terms.append((cleared_c, tuple(triple_part) + single_tail))
    return terms


def eval_exhaustive_product_sum(
    m: int,
    terms: Sequence[Tuple[int, Tuple[int, ...]]],
    atom_table: Sequence[Tuple[ZW, ZW, ZW]] = ATOMS,
) -> Tuple[List[int], List[int]]:
    """Exactly evaluate sum_j c_j * (bigotimes_i atom_table[a_{j,i}]) over ALL 3^m basis states.

    Returns parallel integer arrays (re_part, om_part) of length 3^m in Z[omega].
    Uses incremental Kronecker expansion per term for speed in pure Python.
    """
    dim = 3 ** m
    acc_a = [0] * dim
    acc_b = [0] * dim
    for coeff, atoms in terms:
        if coeff == 0:
            continue
        cur_a = [coeff]
        cur_b = [0]
        for atom_id in atoms:
            f0, f1, f2 = atom_table[atom_id]
            f0a, f0b = f0
            f1a, f1b = f1
            f2a, f2b = f2
            nxt_a: List[int] = []
            nxt_b: List[int] = []
            for ca, cb in zip(cur_a, cur_b):
                # (ca + cb*w)(fa + fb*w) = (ca*fa - cb*fb) + (ca*fb + cb*fa - cb*fb)*w
                if ca == 0 and cb == 0:
                    nxt_a.extend((0, 0, 0))
                    nxt_b.extend((0, 0, 0))
                else:
                    bd0 = cb * f0b
                    bd1 = cb * f1b
                    bd2 = cb * f2b
                    nxt_a.extend((ca * f0a - bd0, ca * f1a - bd1, ca * f2a - bd2))
                    nxt_b.extend((
                        ca * f0b + cb * f0a - bd0,
                        ca * f1b + cb * f1a - bd1,
                        ca * f2b + cb * f2a - bd2,
                    ))
            cur_a = nxt_a
            cur_b = nxt_b
        for idx in range(dim):
            va = cur_a[idx]
            vb = cur_b[idx]
            if va:
                acc_a[idx] += va
            if vb:
                acc_b[idx] += vb
    return acc_a, acc_b


def target_norA_power(m: int, scale: int) -> Tuple[List[int], List[int]]:
    """Exact array of scale * norA^{ot m} across all 3^m states (om_part is all zeros)."""
    cur = [scale]
    for _ in range(m):
        nxt: List[int] = []
        for v in cur:
            nxt.extend((v, v, -2 * v))
        cur = nxt
    return cur, [0] * (3 ** m)


def check_m_exhaustive(
    t: int,
    s: int,
    terms: Sequence[Tuple[int, Tuple[int, ...]]],
    scale: int,
    atom_table: Sequence[Tuple[ZW, ZW, ZW]] = ATOMS,
) -> Tuple[bool, str]:
    m = 3 * t + s
    acc_a, acc_b = eval_exhaustive_product_sum(m, terms, atom_table)
    tgt_a, tgt_b = target_norA_power(m, scale)
    for idx in range(3 ** m):
        if acc_a[idx] != tgt_a[idx] or acc_b[idx] != tgt_b[idx]:
            return False, (
                f"mismatch at idx={idx}: got ({acc_a[idx]}, {acc_b[idx]}), "
                f"expected ({tgt_a[idx]}, {tgt_b[idx]})"
            )
    return True, f"all {3**m:,} amplitudes matched exactly in Z[omega]"


def test_1_single_qutrit_stabilizers() -> None:
    print("[1/7] Checking single-qutrit stabilizer parametrisations (F_3 quadratic forms)...")
    for atom_id in range(4):
        got = eval_single_qutrit_stab(ATOM_STAB_PARAMS[atom_id])
        assert got == ATOMS[atom_id], f"Atom {ATOM_NAMES[atom_id]} mismatch: {got} != {ATOMS[atom_id]}"
        # Also verify indicator invariance: amplitude at x=0 equals amplitude at x=1
        assert got[0] == got[1], f"Atom {ATOM_NAMES[atom_id]} lacks (0,1)-symmetry"
    assert NOR_A[0] == NOR_A[1]
    print("      PASS: norP(0), norP(1), norP(2), norB are valid single-qutrit stabilizer states.")


def test_2_triple_and_incl_excl_identities() -> None:
    print("[2/7] Checking triple phase average (all 27 x 3 entries) & c(u) inversion (u=0..16)...")
    # Direct verification of 3*(norA^{ot 3} + w^k norB^{ot 3}) = sum_{u in F_3} norP(u) ot norP(u) ot norP(u+k)
    psi3_by_weight: Dict[Tuple[int, int], ZW] = {}
    for k in range(3):
        for x0, x1, x2 in itertools.product(range(3), repeat=3):
            lhs = ZERO
            for u in range(3):
                term = zmul(zmul(NOR_P[u][x0], NOR_P[u][x1]), NOR_P[(u + k) % 3][x2])
                lhs = zadd(lhs, term)
            a3 = zmul(zmul(NOR_A[x0], NOR_A[x1]), NOR_A[x2])
            b3 = zmul(zmul(NOR_B[x0], NOR_B[x1]), NOR_B[x2])
            rhs = zscale(3, zadd(a3, zmul(zpow_omega(k), b3)))
            assert lhs == rhs, f"triple_phase_avg failed at k={k}, x={(x0,x1,x2)}"
            w = (x0 == 2) + (x1 == 2) + (x2 == 2)
            key = (k, w)
            if key in psi3_by_weight:
                assert psi3_by_weight[key] == rhs, "triple amplitude not invariant under weight!"
            else:
                psi3_by_weight[key] = rhs

    # Universal binomial inversion in Z[omega][X, Y] for u = 0..16:
    # 3*X^u == sum_{k=0}^2 (X + w^k Y)^u + 3 * sum_{r=3}^u c(r) C(u, r) (X+Y)^{u-r} Y^r
    coeffs_0_10 = [incl_excl_coeff(u) for u in range(11)]
    assert coeffs_0_10 == [0, 0, 0, -1, 4, -10, 19, -28, 28, -1, -80], f"bad c(u): {coeffs_0_10}"
    for u in range(17):
        poly = [ZERO] * (u + 1)  # poly[d] = coeff of X^{u-d} Y^d
        for k in range(3):
            for d in range(u + 1):
                poly[d] = zadd(poly[d], zscale(math.comb(u, d), zpow_omega(k * d)))
        for r in range(3, u + 1):
            cr = incl_excl_coeff(r)
            cur = math.comb(u, r)
            for p in range(u - r + 1):
                d = r + p
                poly[d] = zadd(poly[d], (3 * cr * cur * math.comb(u - r, p), 0))
        expected = [(3, 0)] + [ZERO] * u
        assert poly == expected, f"universal polynomial identity failed at u={u}"
    print(f"      PASS: triple average (81/81) & universal c(u) identity (u=0..16); c(0..10)={coeffs_0_10}.")


def test_3_exhaustive_small_m() -> None:
    print("[3/7] Exhaustive 3^m verification in pure Z[omega] (no symmetry quotient)...")
    # m = 1 (rank 2): norA = norP(0) - norB
    ok, msg = check_m_exhaustive(0, 1, [(1, (0,)), (-1, (3,))], scale=1)
    assert ok, f"m=1 failed: {msg}"
    print(f"      m= 1  rank= 2  (base block: norP(0)-norB)     PASS  ({msg})")

    # m = 2 (rank 3): R(0, 2) = 3
    terms_0_2 = generate_family_terms(0, 2)
    assert len(terms_0_2) == 3 and len({a for _, a in terms_0_2}) == 3
    ok, msg = check_m_exhaustive(0, 2, terms_0_2, scale=3)
    assert ok, f"m=2 failed: {msg}"
    print(f"      m= 2  rank= 3  (t=0, s=2)                     PASS  ({msg})")

    # m = 3 (rank 4): 3 * norA^{ot 3} = sum_u norP(u)^{ot 3} - 3 * norB^{ot 3}
    terms_m3 = [(1, (0, 0, 0)), (1, (1, 1, 1)), (1, (2, 2, 2)), (-3, (3, 3, 3))]
    ok, msg = check_m_exhaustive(1, 0, terms_m3, scale=3)
    assert ok, f"m=3 failed: {msg}"
    print(f"      m= 3  rank= 4  (base block: Psi3(0)-norB^3)   PASS  ({msg})")

    # m = 4 (rank 7): Labib & Russo arXiv:2605.28586 App. A.3.3 (NOT from R(t, s))
    # Checking all 81 amplitudes of 36 * |N>^{ot 4} = norA^{ot 4} in pure Z[omega]:
    # Using stabrank NorrellM4Pointwise.lean scaled by 36:
    #   alphaN0 = sqrt(3)/4 * omega, alphaN1 = sqrt(3)/4 * xi where sqrt(3)*xi = 1 - omega^2 = (2, 1)
    #   alphaN6 = omega^2 / 4.
    #   sN0' has 1/(3*sqrt(3)) => 36*alphaN0*sN0' = 3*omega * phase
    #   sN1' has 1/9           => 36*alphaN1*sN1' = (1-omega^2) * phase
    #   sN2',sN3',sN5' have 1/3 => 36*alphaN1*sN'  = 3*(1-omega^2) * phase
    #   sN4' has 1/(3*sqrt(3)) => 36*alphaN4*sN4' = 3*omega * phase
    #   sN6' has 1/9           => 36*alphaN6*sN6' = omega^2
    c_3w = zscale(3, OMEGA)
    c_1mw2 = (2, 1)
    c_3_1mw2 = zscale(3, c_1mw2)
    for y0, y1, y2, y3 in itertools.product(range(3), repeat=4):
        a0, a1, a2, a3 = int(y0 == 2), int(y1 == 2), int(y2 == 2), int(y3 == 2)
        acc = ZERO
        if y1 == 2:
            acc = zadd(acc, zmul(c_3w, zpow_omega(2 * a0 + a2 + 2 * a3)))
        acc = zadd(acc, zmul(c_1mw2, zpow_omega(2 * a0 + 2 * a1 + a2 + a3)))
        if y0 == 2 and y3 == 2:
            acc = zadd(acc, zmul(c_3_1mw2, zpow_omega(a1 + a2)))
        if y2 == 2 and y3 == 2:
            acc = zadd(acc, zmul(c_3_1mw2, zpow_omega(2 * a0 + a1)))
        if y0 == 2:
            acc = zadd(acc, zmul(c_3w, zpow_omega(2 * a1 + 2 * a2 + a3)))
        if y1 == 2 and y2 == 2:
            acc = zadd(acc, zmul(c_3_1mw2, zpow_omega(a0 + 2 * a3)))
        acc = zadd(acc, OMEGA2)
        tgt = ((-2) ** (a0 + a1 + a2 + a3), 0)
        assert acc == tgt, f"m=4 (LR/Pullagurla) mismatch at {(y0,y1,y2,y3)}: {acc} != {tgt}"
    print("      m= 4  rank= 7  (Labib-Russo; NOT from R(t,s)) PASS  (all 81 amplitudes matched in Z[omega])")

    # Exhaustive R(t, s) instances: m = 5, 8, 10
    for t, s, exp_rank, credit in [
        (1, 2, 10, "matches stabrank PR #171/#194"),
        (2, 2, 36, "matches Pullagurla 2026-12-04"),
        (3, 1, 92, "matches Pullagurla 2026-12-04"),
    ]:
        t0 = time.perf_counter()
        terms = generate_family_terms(t, s)
        assert len(terms) == exp_rank == R_bound(t, s)
        assert len({a for _, a in terms}) == exp_rank, "duplicate product terms detected"
        assert all(c != 0 for c, _ in terms), "unexpected zero coefficient"
        ok, msg = check_m_exhaustive(t, s, terms, scale=3 ** (t + 1))
        dt = time.perf_counter() - t0
        assert ok, f"m={3*t+s} failed: {msg}"
        print(f"      m={3*t+s:2d}  rank={exp_rank:2d}  (t={t}, s={s}; {credit}) PASS  ({msg}, {dt:.2f}s)")


def test_4_lossless_symmetry_and_m21_raw() -> None:
    print("[4/7] Lossless exact Z[omega] orbit verification covering ALL 3^m states (m=11..24)...")
    # Precompute triple block amplitudes (unscaled by 1/3):
    #   A3[w] = (-2)^w, B3[w] = -1, Z3[k][w] = A3[w] + omega^k * B3[w]
    # Note Test 2 ALREADY verified directly that for every (x0,x1,x2) in F_3^3 of weight w,
    #   sum_{u in F_3} norP(u)(x0) norP(u)(x1) norP(u+k)(x2) == 3 * Z3[k][w].
    A3 = [((-2) ** w, 0) for w in range(4)]
    B3 = (-1, 0)
    Z3 = [[zadd(A3[w], zmul(zpow_omega(k), B3)) for w in range(4)] for k in range(3)]
    mult3 = [math.comb(3, w) * (2 ** (3 - w)) for w in range(4)]
    assert sum(mult3) == 27

    A1 = [(1, 0), (-2, 0)]
    B1 = (-1, 0)
    Z1 = [[zadd(A1[a], zmul(zpow_omega(k), B1)) for a in range(2)] for k in range(3)]
    mult1 = [2, 1]

    def zpow(base: ZW, exp: int) -> ZW:
        res = ONE
        b = base
        e = exp
        while e:
            if e & 1:
                res = zmul(res, b)
            b = zmul(b, b)
            e >>= 1
        return res

    cases = [
        (3, 2, 139),
        (4, 0, 256),
        (4, 1, 323),
        (5, 0, 835),
        (5, 1, 1211),
        (6, 0, 2881),
        (6, 1, 4790),
        (7, 0, 10552),
        (8, 0, 40750),
    ]
    for t, s, exp_rank in cases:
        m = 3 * t + s
        assert R_bound(t, s) == exp_rank
        total_states = 0
        orbit_count = 0
        # Compositions (n0, n1, n2, n3) summing to t
        for n0 in range(t + 1):
            for n1 in range(t - n0 + 1):
                for n2 in range(t - n0 - n1 + 1):
                    n3 = t - n0 - n1 - n2
                    ns = (n0, n1, n2, n3)
                    t_mult = (
                        math.factorial(t)
                        // (math.factorial(n0) * math.factorial(n1) * math.factorial(n2) * math.factorial(n3))
                        * (mult3[0] ** n0)
                        * (mult3[1] ** n1)
                        * (mult3[2] ** n2)
                        * (mult3[3] ** n3)
                    )
                    for s2 in range(s + 1):
                        s01 = s - s2
                        s_mult = math.comb(s, s2) * (mult1[0] ** s01) * (mult1[1] ** s2)
                        total_states += t_mult * s_mult
                        orbit_count += 1

                        # Target: 3 * norA^{ot m} (since we already divided each triple factor by 3 via Test 2)
                        tgt = zscale(3, zpow((-2, 0), n1 + 2 * n2 + 3 * n3 + s2))

                        # Outer sum: sum_{k=0}^2 prod Z3[k][w]^{n_w} * Z1[k][0]^{s01} * Z1[k][1]^{s2}
                        outer_val = ZERO
                        for k in range(3):
                            prod_k = ONE
                            for w in range(4):
                                prod_k = zmul(prod_k, zpow(Z3[k][w], ns[w]))
                            prod_k = zmul(prod_k, zpow(Z1[k][0], s01))
                            prod_k = zmul(prod_k, zpow(Z1[k][1], s2))
                            outer_val = zadd(outer_val, prod_k)

                        # Correction sum: 3 * sum_{|T|>=3} c(|T|) prod_{i not in T} Z_i(0) prod_{i in T} B_i
                        # Sum over choices (d0,d1,d2,d3) dropped from triple weight classes and (e0,e1) from singles
                        corr_val = ZERO
                        # Compute polynomial g(x) = prod_w (Z3[0][w] + B3*x)^{n_w} * (Z1[0][0] + B1*x)^{s01} * (Z1[0][1] + B1*x)^{s2}
                        # degree <= t + s; exact in Z[omega][x]!
                        poly = [ONE]
                        factors = (
                            [(Z3[0][w], B3) for w in range(4) for _ in range(ns[w])]
                            + [(Z1[0][0], B1)] * s01
                            + [(Z1[0][1], B1)] * s2
                        )
                        for z0, b0 in factors:
                            nxt = [ZERO] * (len(poly) + 1)
                            for deg, pv in enumerate(poly):
                                nxt[deg] = zadd(nxt[deg], zmul(pv, z0))
                                nxt[deg + 1] = zadd(nxt[deg + 1], zmul(pv, b0))
                            poly = nxt
                        for u_card in range(3, len(poly)):
                            cu = incl_excl_coeff(u_card)
                            corr_val = zadd(corr_val, zscale(3 * cu, poly[u_card]))

                        assert zadd(outer_val, corr_val) == tgt, (
                            f"orbit mismatch at (t={t}, s={s}), ns={ns}, s2={s2}"
                        )
        assert total_states == 3 ** m, f"orbit partition mismatch: {total_states} != {3**m}"
        print(
            f"      m={m:2d}  rank={exp_rank:5d}  (t={t}, s={s})  "
            f"PASS  ({orbit_count:3d} exact orbits = {total_states:,} states)"
        )

    # Materialize ALL 10,552 raw pure-product 21-qutrit terms for (t=7, s=0) and spot-check raw unfactored sum
    t0 = time.perf_counter()
    terms_21 = generate_family_terms(7, 0)
    assert len(terms_21) == 10552
    atom_set = {a for _, a in terms_21}
    assert len(atom_set) == 10552, "m=21 has duplicate product terms!"
    assert all(c != 0 for c, _ in terms_21), "m=21 has zero coefficient!"
    assert all(len(a) == 21 and all(0 <= x <= 3 for x in a) for _, a in terms_21)

    rng = random.Random(20261208)
    probes: List[Tuple[int, ...]] = [
        (0,) * 21,
        (1,) * 21,
        (2,) * 21,
        tuple(i % 3 for i in range(21)),
        tuple((2 - i) % 3 for i in range(21)),
    ]
    # One deterministic sample of every 2-digit Hamming weight 0..21
    for w in range(22):
        vec = [2] * w + [rng.choice((0, 1)) for _ in range(21 - w)]
        rng.shuffle(vec)
        probes.append(tuple(vec))
    # Plus 37 random F_3^21 points (total 64 probes)
    for _ in range(37):
        probes.append(tuple(rng.randrange(3) for _ in range(21)))

    scale_21 = 3 ** 8  # 6561
    # Fast table for atom evaluations: ATOMS[atom_id][digit]
    for x in probes:
        acc_a = 0
        acc_b = 0
        for coeff, atoms in terms_21:
            pa = coeff
            pb = 0
            for pos in range(21):
                fa, fb = ATOMS[atoms[pos]][x[pos]]
                if fa == 0 and fb == 0:
                    pa = 0
                    pb = 0
                    break
                bd = pb * fb
                pa, pb = pa * fa - bd, pa * fb + pb * fa - bd
            acc_a += pa
            acc_b += pb
        w2 = sum(1 for d in x if d == 2)
        tgt_a = scale_21 * ((-2) ** w2)
        assert acc_a == tgt_a and acc_b == 0, f"m=21 raw 10,552-term mismatch at {x}"
    dt = time.perf_counter() - t0
    print(
        f"      m=21 raw 10,552-term check: all 10,552 terms pairwise distinct & nonzero; "
        f"{len(probes)} raw F_3^21 probes matched exactly ({dt:.2f}s)."
    )


def test_5_closed_form_and_integer_certificates() -> None:
    print("[5/7] Checking R(t,0) closed form, integer exponent certificates & global optimality...")
    for t in range(3, 41):
        lhs = 2 * R_bound(t, 0)
        rhs = 2 * (4 ** t) - (t + 9) * (t - 4) * (3 ** (t - 2))
        assert lhs == rhs, f"R({t}, 0) closed form failed: {lhs} != {rhs}"

    # Verify nonvanishing of c(u) for 3 <= u <= 30
    for u in range(3, 31):
        assert incl_excl_coeff(u) != 0, f"c({u}) vanished unexpectedly"

    # Exact integer inequalities matching LeanProofs.NorrellProductFamily
    assert 2 ** 1054 < 3 ** 665
    assert 36 ** 527 < 3 ** 1719
    assert 1719 * 1_000_000 < 407733 * (8 * 527)       # gamma(8) < 0.407733
    assert 10552 ** 289 < 3 ** 2437
    assert 2437 * 1_000_000 < 401549 * (21 * 289)      # gamma(21) < 0.401549
    assert 3 ** 2749 < 10552 ** 326                   # lower bracket check:
    assert 401548 * (21 * 326) < 2749 * 1_000_000      # 0.401548 < gamma(21) < 0.401549!
    assert 10552 ** 397 < 2 ** 5306
    assert 5306 * 1_000_000 < 636440 * (21 * 397)      # log2(10552)/21 < 0.636440
    assert 10552 * (10 ** 126) < 1554488 ** 21         # 10552^(1/21) < 1.554488
    assert 1554487 ** 21 < 10552 * (10 ** 126)         # 1.554487 < 10552^(1/21) < 1.554488!

    # Strict cross-multiplied exponent improvements
    assert 36 ** 5 < 10 ** 8       # m=8 beats m=5 (stabrank)
    assert 323 ** 8 < 36 ** 13     # m=13 beats m=8 (Pullagurla)
    assert 10552 ** 13 < 323 ** 21 # m=21 beats m=13
    assert 10552 ** 8 < 36 ** 21   # m=21 beats m=8 (Pullagurla)
    assert 10552 ** 24 < 40750 ** 21  # m=21 beats m=24

    # Exact zero-float global optimality scan over ALL (t, s) with 1 <= 3t + s <= 100
    best_r, best_m, best_pair = 10552, 21, (7, 0)
    checked = 0
    for t in range(34):
        for s in range(101 - 3 * t):
            m = 3 * t + s
            if m < 1:
                continue
            r = R_bound(t, s)
            checked += 1
            if (t, s) == best_pair:
                assert r == best_r
                continue
            # Strictly worse iff best_r^m < r^best_m
            assert best_r ** m < r ** best_m, f"(t={t}, s={s}) tied or beat (7, 0): R={r}, m={m}"

    # Verify all-(t, s) tail dominance for m >= 101 using exact elementary lower bound:
    # R(t, s) = 3^{t+1} + 4^t * 2^s - [sum_{u<=2} C(t,j)C(s,l) 3^j]
    # For u <= 2, missing sum <= (1 + t/3 + s + t^2/18 + ts/3 + s^2/2) * 3^t < (t+s+2)^2 * 3^t.
    # At base B = 1554488 / 10^6 (where 10552 < B^21), B^3 = 3.7563... < 4 and B < 2.
    # For m = 3t + s >= 101:
    #   4^t * 2^s / B^{3t+s} = (4/B^3)^t * (2/B)^s >= (4/B^3)^{m/3} (since 4/B^3 < (2/B)^3)
    #   and (t+s+2)^2 * 3^t / (4^t * 2^s) = (t+s+2)^2 * (3/4)^t * (1/2)^s <= (m+2)^2 * (3/4)^{m/3}.
    # Check exact integers at m = 101 (t0 = 33, floor(m/3) = 33):
    #   4 / B^3 > 1.0648 (since 4 * 10^18 > 1.0648 * 1554488^3)
    #   (2 / B)^3 > 2.129 > 4 / B^3
    assert 4 * (10 ** 18) > 1554488 ** 3  # 4 > B^3
    assert 2 * (10 ** 6) > 1554488        # 2 > B
    assert (2 ** 3) > 4                   # (2/B)^3 > 4/B^3
    # Verify exact ratio (4^t * 2^s - (t+s+2)^2 * 3^t) > B^{3t+s} at boundary m = 101
    B_num, B_den = 1554488, 1_000_000
    for t in range(34):
        s = 101 - 3 * t
        lb_num = (4 ** t) * (2 ** s) - ((t + s + 2) ** 2) * (3 ** t)
        assert lb_num * (B_den ** 101) > (B_num ** 101), f"tail bound failed at {(t, s)}"
    print(
        f"      PASS: R(t,0) closed form (t=3..40), exact integer brackets "
        f"0.401548 < gamma(21) < 0.401549, unique optimum (7,0) over all {checked} pairs with m<=100 "
        f"(and m>=101 tail boundary verified)."
    )


def test_6_optional_stabrank_m5(path: str) -> None:
    if not path:
        print("[6/7] Skipping --stabrank-m5 inspection (no path passed).")
        return
    print(f"[6/7] Inspecting stabrank m=5 witness ({path}) for pure product structure...")
    doc = json.load(open(path, "r", encoding="utf-8"))
    terms = doc["witness"]["terms"]
    assert doc["orbit"] == "N" and doc["m"] == 5 and doc["rank"] == 10 and len(terms) == 10
    for idx, term in enumerate(terms):
        k = int(term["k"])
        W = term.get("W", [])
        Q = term.get("Q", [[0] * k for _ in range(k)])
        used_cols = set()
        for row in W:
            nz = [c for c, val in enumerate(row) if (val % 3) != 0]
            assert len(nz) == 1, f"term {idx} row has weight {len(nz)} != 1 (entangled support)"
            assert nz[0] not in used_cols, f"term {idx} shares support column {nz[0]}"
            used_cols.add(nz[0])
        for i in range(k):
            for j in range(k):
                if i != j:
                    assert (Q[i][j] % 3) == 0, f"term {idx} has off-diagonal Q[{i}][{j}]={Q[i][j]}"
    print("      PASS: all 10 terms in N-m5-upper-10.json have disjoint weight-1 W rows and diagonal Q (pure product states).")


def test_7_negative_controls() -> None:
    print("[7/7] Running 6 corrupted-witness negative controls (all MUST be rejected)...")
    # Control 1: drop last term from m=5 (10 -> 9)
    t5 = generate_family_terms(1, 2)
    ok, _ = check_m_exhaustive(1, 2, t5[:-1], scale=9)
    assert not ok, "Control 1 (dropped term) unexpectedly passed!"

    # Control 2: flip sign of term 0 in m=5
    t5_flip = [(-t5[0][0], t5[0][1])] + t5[1:]
    ok, _ = check_m_exhaustive(1, 2, t5_flip, scale=9)
    assert not ok, "Control 2 (flipped sign) unexpectedly passed!"

    # Control 3: wrong c(3) = -2 in m=8
    t8_badc = generate_family_terms(2, 2, coeff_override={3: -2})
    ok, _ = check_m_exhaustive(2, 2, t8_badc, scale=27)
    assert not ok, "Control 3 (wrong c(3)) unexpectedly passed!"

    # Control 4: corrupted stabilizer linear phase l=[2] -> l=[1] on norP(1)
    bad_param = dict(ATOM_STAB_PARAMS[1], l=[1])
    assert eval_single_qutrit_stab(bad_param) != ATOMS[1], "Control 4 (bad phase l) passed!"

    # Control 5: swap norP(1) <-> norP(2) in one term of m=8
    t8 = generate_family_terms(2, 2)
    idx_swap = next(i for i, (_, a) in enumerate(t8) if 1 in a)
    c0, a0 = t8[idx_swap]
    a_mut = tuple(2 if v == 1 else v for v in a0)
    t8_swap = list(t8)
    t8_swap[idx_swap] = (c0, a_mut)
    ok, _ = check_m_exhaustive(2, 2, t8_swap, scale=27)
    assert not ok, "Control 5 (swapped atom) unexpectedly passed!"

    # Control 6: wrong cleared denominator scale 9 -> 10 on m=5
    ok, _ = check_m_exhaustive(1, 2, t5, scale=10)
    assert not ok, "Control 6 (wrong scalar) unexpectedly passed!"

    print("      PASS: all 6 corrupted-witness negative controls rejected as expected.")


def main(argv: Sequence[str]) -> int:
    parser = argparse.ArgumentParser(description="Zero-float Z[omega] Norrell stabilizer-rank verifier.")
    parser.add_argument(
        "--stabrank-m5",
        default="",
        help="Optional path to unitaryfoundation/stabrank bounds/N-m5-upper-10.json",
    )
    args = parser.parse_args(argv)

    t_start = time.perf_counter()
    print("=== Norrell Product Stabilizer Family: Standalone Zero-Float Z[omega] Verifier ===")
    print(f"Python: {sys.version.split()[0]} (stdlib only; zero float arithmetic in proofs)")
    test_1_single_qutrit_stabilizers()
    test_2_triple_and_incl_excl_identities()
    test_3_exhaustive_small_m()
    test_4_lossless_symmetry_and_m21_raw()
    test_5_closed_form_and_integer_certificates()
    test_6_optional_stabrank_m5(args.stabrank_m5)
    test_7_negative_controls()
    elapsed = time.perf_counter() - t_start
    print(f"=== ALL CHECKS PASSED (elapsed {elapsed:.2f}s) ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
