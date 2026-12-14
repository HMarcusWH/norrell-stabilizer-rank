#!/usr/bin/env python3
"""Independent exact audit of exported singleton-assisted full witnesses.

For small witnesses, check every physical Boolean amplitude (covering every
qutrit amplitude because coordinates 0 and 1 agree).  For every witness,
subtract a prior certified full witness, group the literal changed terms by
their outside atom word, and verify each remaining local tensor is zero.
This verifies the emitted large witness itself, not just its derivation label.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
from fractions import Fraction
import hashlib
import importlib.util
import json
from math import lcm
import os
from pathlib import Path
import sys
import time

ROOT=Path(__file__).resolve().parent
W=((1,0),(0,1),(-1,-1))
PHYSICAL=(((0,0),(-3,0)),((1,-1),(-2,-1)),((2,1),(-1,1)),((-1,0),(-1,0)))
AB=(((1,0),W[0]),((1,0),W[1]),((1,0),W[2]),((0,0),(1,0)))


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def mul(x,y):
    a,b=x
    c,d=y
    return a*c-b*d,a*d+b*c-b*d


def expanded(terms,n,atoms):
    out=[[0,0] for _ in range(1<<n)]
    for word,coefficient in terms.items():
        active=[(0,coefficient)]
        for atom in word:
            next_active=[]
            for index,value in active:
                for bit,factor in enumerate(atoms[atom]):
                    result=mul(value,factor)
                    if result!=(0,0):
                        next_active.append((index*2+bit,result))
            active=next_active
        for index,value in active:
            out[index][0]+=value[0]
            out[index][1]+=value[1]
    return out


def load_witness(path):
    data=json.loads(Path(path).read_text())
    assert data['schema']=='norrell-product-witness/v1'
    assert data['atom_order']==['P0','P1','P2','B']
    n=data['copies']
    terms={tuple(word):tuple(coefficient) for coefficient,word in data['terms']}
    assert len(terms)==len(data['terms'])==data['rank_bound']
    assert all(len(word)==n and all(atom in range(4) for atom in word)
               and coefficient!=(0,0) and all(type(x) is int for x in coefficient)
               for word,coefficient in terms.items())
    assert data['denominator']>0
    return data,terms


def baseline_witness(n,baseline,original):
    if n==12:
        path=baseline/'norrell_work/phase_search/N-m12-mixed-upper-231.json'
        data,terms=load_witness(path)
        return data['denominator'],terms,{'kind':'prior_full_witness','path':str(path.relative_to(baseline)),'sha256':sha(path)}
    s=n%3
    assert s in (1,2)
    t=(n-s)//3
    terms={tuple(word):(int(c),0) for c,word in original.generate_family_terms(t,s)}
    return 3**(t+1),terms,{'kind':'prior_exact_family_generator','parameters':{'t':t,'s':s},'terms':len(terms)}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--candidates',type=Path,default=ROOT.parent/'block_search')
    ap.add_argument('--baseline',type=Path,default=Path(os.environ.get('NORRELL_BASELINE',ROOT.parent/'baseline')))
    ap.add_argument('--output',type=Path,default=ROOT/'fiber_witnesses')
    args=ap.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    old_source=args.baseline/'inputs/norrell-product-stabilizer-rank-v1/verify/verify_norrell_product_family.py'
    sys.dont_write_bytecode=True
    spec=importlib.util.spec_from_file_location('norrell_prior_exact_family',old_source)
    original=importlib.util.module_from_spec(spec)
    sys.modules[spec.name]=original
    spec.loader.exec_module(original)
    receipts=[]
    start=time.process_time()
    for path in sorted(args.candidates.glob('N-m*-fiber-upper-*.json')):
        data,terms=load_witness(path)
        n=data['copies']
        denominator=data['denominator']
        prior_d,prior_terms,prior_source=baseline_witness(n,args.baseline,original)
        common=lcm(denominator,prior_d)
        delta=defaultdict(lambda:[0,0])
        for sign,d,source in ((1,denominator,terms),(-1,prior_d,prior_terms)):
            for word,coefficient in source.items():
                for j in (0,1):
                    delta[word][j]+=sign*(common//d)*coefficient[j]
        delta={word:tuple(co) for word,co in delta.items() if co!=[0,0]}
        sizes=data['block_sizes']
        assert sum(sizes)==n
        selected=set(data['refined_macro_indices'])
        active=[]
        cursor=0
        for block,size in enumerate(sizes):
            if block in selected:
                active.extend(range(cursor,cursor+size))
            cursor+=size
        outside=[i for i in range(n) if i not in active]
        groups=defaultdict(dict)
        for word,coefficient in delta.items():
            outer=tuple(word[i] for i in outside)
            inner=tuple(word[i] for i in active)
            assert inner not in groups[outer]
            groups[outer][inner]=coefficient
        for outer,inner_terms in groups.items():
            values=expanded(inner_terms,len(active),AB)
            assert all(value==[0,0] for value in values),(path.name,outer)
        assert groups
        # A nonzero perturbation of a local tensor coefficient must be visible.
        first_group=next(iter(groups.values()))
        corrupt=dict(first_group)
        first_word=next(iter(corrupt))
        old=corrupt[first_word]
        corrupt[first_word]=(old[0]+1,old[1])
        corrupt_values=expanded(corrupt,len(active),AB)
        assert any(value!=[0,0] for value in corrupt_values)
        direct=None
        if n<=13:
            values=expanded(terms,n,PHYSICAL)
            for index,value in enumerate(values):
                expected=[denominator*((-2)**index.bit_count()),0]
                assert value==expected,(path.name,index,value,expected)
            direct={'method':'independent physical qutrit amplitudes with exact integer Eisenstein arithmetic',
                    'all_boolean_patterns':1<<n,'all_qutrit_coordinates_covered':3**n,'passed':True}
        item={'witness':path.name,'witness_sha256':sha(path),'copies':n,
              'term_count':len(terms),'prior_term_count':len(prior_terms),
              'term_saving':len(prior_terms)-len(terms),'denominator':denominator,
              'source_prior':prior_source,'delta_terms':len(delta),
              'selected_physical_coordinates':active,'outside_word_fibers':len(groups),
              'exact_local_tensor_coefficients_checked':len(groups)*(1<<len(active)),
              'all_delta_fibers_zero':True,'corrupt_coefficient_rejected':True,
              'direct_full_physical_check':direct,'status':'pass'}
        receipts.append(item)
        print(json.dumps({'witness':path.name,'status':'pass','fibers':len(groups),
                          'full_physical_check':direct is not None}),flush=True)
    result={'status':'pass','generator_sha256':sha(__file__),
            'prior_generator_sha256':sha(old_source),'cpu_seconds':time.process_time()-start,
            'scope':'Exact upper-bound witnesses relative to the replayed prior campaign; equality of all emitted terms is independently checked by literal delta-fiber cancellation. No rank lower bound or global optimality claim.',
            'witnesses':receipts}
    (args.output/'receipt.json').write_text(json.dumps(result,indent=2)+'\n')


if __name__=='__main__':
    main()
