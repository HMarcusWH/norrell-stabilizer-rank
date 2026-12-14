#!/usr/bin/env python3
"""Replay every emitted controller certificate without importing its solver.

Exact integer/Fraction arithmetic rebuilds the native matrices. Modular
rejections receive a stronger independent rational augmented-rank check.
Repeated identical certificates are replayed once per exact task and then
matched by their canonical bytes; this cache is only for the offline audit.
"""
import argparse
from collections import Counter,defaultdict
from fractions import Fraction as Q
import hashlib
import json
from pathlib import Path
from statistics import median
import time

ROOT=Path(__file__).resolve().parent
ROUTES=('full','modular','projected')
OMEGA=((1,0),(0,1),(-1,-1))

def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def mul(x,y):
    a,b=x;c,d=y
    return a*c-b*d,a*d+b*c-b*d

def rebuild(task):
    columns=[]
    for word in task['support']:
        column=[(1,0)]
        for atom in word:
            factor=((1,0),OMEGA[atom]) if atom<3 else ((0,0),(1,0))
            column=[mul(x,y) for x in column for y in factor]
        columns.append(column)
    scale=task['column_scale'];rows=[];rhs=[]
    for position,target in enumerate(task['target']):
        entries=[column[position] for column in columns]
        rows.append([scale*a for a,b in entries]+[-scale*b for a,b in entries])
        rows.append([scale*b for a,b in entries]+[scale*(a-b) for a,b in entries])
        rhs.extend(target)
    return rows,rhs

def dot(xs,ys):return sum((a*b for a,b in zip(xs,ys,strict=True)),Q(0))

def exact_ranks(rows,rhs):
    """Independent rational echelon elimination, used only in offline audit."""
    data=[[Q(x) for x in row+[value]] for row,value in zip(rows,rhs,strict=True)]
    rank=0;lhs=0;n=len(rows[0])
    for column in range(n+1):
        pivot=next((i for i in range(rank,len(data)) if data[i][column]),None)
        if pivot is None:continue
        data[rank],data[pivot]=data[pivot],data[rank]
        lead=data[rank][column]
        for i in range(rank+1,len(data)):
            if not data[i][column]:continue
            factor=data[i][column]/lead
            for j in range(column,n+1):data[i][j]-=factor*data[rank][j]
        rank+=1
        lhs+=column<n
        if rank==len(data):break
    return lhs,rank

def verify(rows,rhs,certificate):
    kind=certificate['kind']
    if kind=='point':
        x=list(map(Q,certificate['point']))
        assert len(x)==len(rows[0])
        assert all(dot(row,x)==value for row,value in zip(rows,rhs,strict=True))
        return 'FEASIBLE'
    if kind=='left':
        y=list(map(Q,certificate['left']))
        assert len(y)==len(rows)
        assert all(dot(y,column)==0 for column in zip(*rows,strict=True))
        assert dot(y,rhs)!=0
        return 'INFEASIBLE'
    assert kind=='modular'
    assert certificate['prime']==1009
    assert certificate['rank']==len(rows[0]) and certificate['augmented_rank']==len(rows[0])+1
    assert exact_ranks(rows,rhs)==(len(rows[0]),len(rows[0])+1)
    return 'INFEASIBLE'

def check_curve(arm):
    records=arm['records']
    overhead=max(0.0,arm['cpu_seconds']-sum(r['cpu_seconds'] for r in records))/len(records)
    for observed in arm['budget_curve']:
        budget=observed['budget_cpu_seconds'];elapsed=0.0;done=0;unresolved=0;attempts=0;overshoot=0.0
        for record in records:
            if elapsed>=budget:break
            elapsed+=record['cpu_seconds']+overhead;attempts+=1
            if elapsed<=budget:
                unresolved+=record['disposition']=='UNRESOLVED'
                done+=record['disposition']!='UNRESOLVED'
            else:overshoot=elapsed-budget
        assert observed['attempted']==attempts
        assert observed['completed_before_budget']==done
        assert observed['unresolved_before_budget']==unresolved
        assert abs(observed['charged_cpu_seconds']-elapsed)<1e-12
        assert abs(observed['nonpreemptible_overshoot_seconds']-overshoot)<1e-12

def state():
    return {'ema':{},'failure_streak':0,'projection_locked':False,'anchor_certificates_since_lock':0,'tasks':0}

def check_route(record,costs,states):
    policy=record['policy'];key=record['bucket']
    current=state() if policy=='racr_no_memory' else states.setdefault(key,state())
    if policy in ('anchor','fixed_modular','fixed_projected'):
        expected={'anchor':'full','fixed_modular':'modular','fixed_projected':'projected'}[policy]
    else:
        scores=dict(costs[key])
        if policy.startswith('racr'):
            scores.update(current['ema'])
            if current['projection_locked']:scores.pop('projected',None)
        expected=min(scores,key=lambda r:(scores[r],ROUTES.index(r)))
    assert record['route']==expected
    assert record['memory_before']=={k:v for k,v in current.items() if k!='ema'}
    if policy.startswith('racr'):
        route=record['route'];cpu=record['route_cpu_seconds'];meter=record['metrics']
        current['ema'][route]=.75*current['ema'].get(route,cpu)+.25*cpu
        current['tasks']+=1
        if route=='projected':
            current['failure_streak']=current['failure_streak']+1 if meter.get('projection_failures',0) else 0
            if current['failure_streak']>=2:
                current['projection_locked']=True;current['anchor_certificates_since_lock']=0
        elif current['projection_locked'] and meter.get('full_solves',0) and record['disposition']!='UNRESOLVED':
            current['anchor_certificates_since_lock']+=1
            if current['anchor_certificates_since_lock']>=2:
                current['projection_locked']=False;current['failure_streak']=0;current['anchor_certificates_since_lock']=0
    assert record['memory_after']=={k:v for k,v in current.items() if k!='ema'}

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--controller',type=Path,default=ROOT.parent/'controller')
    ap.add_argument('--output',type=Path,default=ROOT/'controller_certificate_replay.json')
    args=ap.parse_args();start=time.process_time()
    frozen=json.loads((args.controller/'freeze.json').read_text())
    assert sha(args.controller/'benchmark.py')==frozen['source_sha256']
    assert sha(args.controller/'evaluation.json')==frozen['evaluation_sha256']
    assert sha(args.controller/'calibration.json')==frozen['calibration_sha256']
    tasks={t['id']:t for t in json.loads((args.controller/'evaluation.json').read_text())}
    matrices={key:rebuild(task) for key,task in tasks.items()}
    calibration=json.loads((args.controller/'calibration_results.json').read_text())
    evaluation=json.loads((args.controller/'evaluation_results.json').read_text())
    seen={};truth={};counts=Counter();unique_counts=Counter();trace_hashes={};total=0;curve_count=0;arms=[]
    for repetition in evaluation['repetitions']:
        r=repetition['repetition']
        for arm in repetition['arms']:
            policy=arm['policy'];path=args.controller/f'trace_r{r}_{policy}.jsonl'
            trace_hashes[path.name]=sha(path)
            records=[json.loads(line) for line in path.read_text().splitlines()]
            assert len(records)==len(tasks)==len(arm['records'])
            assert len({record['id'] for record in records})==len(tasks)
            states={};outcomes=Counter()
            for record,timed_record in zip(records,arm['records'],strict=True):
                assert {k:v for k,v in timed_record.items() if k not in ('cpu_seconds','wall_seconds')}=={k:v for k,v in record.items() if k!='certificate'}
                task=tasks[record['id']]
                assert task['family_fingerprint']==record['family_fingerprint']
                assert record['rational_operations']<=frozen['per_task_rational_cap']
                assert record['peak_rational_bits']<=frozen['max_bits']
                check_route(record,calibration['costs'],states)
                cert=record['certificate'];assert cert is not None
                key=(record['id'],json.dumps(cert,sort_keys=True))
                if key not in seen:
                    seen[key]=verify(*matrices[record['id']],cert)
                    unique_counts[cert['kind']]+=1
                actual=seen[key]
                assert record['disposition']==actual
                assert truth.setdefault(record['id'],actual)==actual
                counts[cert['kind']]+=1;outcomes[actual]+=1;total+=1
            assert dict(outcomes)==arm['outcomes']
            assert sum(x['rational_operations'] for x in records)==arm['rational_operations']
            check_curve(arm);curve_count+=len(arm['budget_curve'])
            expected_cold=arm['cpu_seconds']+(calibration['cpu_seconds'] if policy in ('greedy','racr','racr_no_memory') else 0)
            assert abs(expected_cold-arm['cold_start_cpu_seconds'])<1e-12
            arms.append({'repetition':r,'policy':policy,'outcomes':dict(outcomes),'all_certificates_pass':True})
    assert truth==evaluation['truth_labels_after_comparison']
    for policy,reported in evaluation['aggregate'].items():
        sources=[next(a for a in r['arms'] if a['policy']==policy) for r in evaluation['repetitions']]
        assert reported['median_cpu_seconds']==median(a['cpu_seconds'] for a in sources)
        assert reported['median_cold_start_cpu_seconds']==median(a['cold_start_cpu_seconds'] for a in sources)
    ratios=[]
    for repetition in evaluation['repetitions']:
        arms_by_policy={a['policy']:a for a in repetition['arms']}
        ratios.append(arms_by_policy['racr']['cpu_seconds']/arms_by_policy['fixed_modular']['cpu_seconds'])
    out={'status':'pass','generator_sha256':sha(__file__),'frozen_source_sha256':frozen['source_sha256'],
         'evaluation_results_sha256':sha(args.controller/'evaluation_results.json'),'trace_sha256':trace_hashes,
         'emitted_certificates_checked':total,'distinct_task_certificate_pairs_replayed':len(seen),
         'certificate_kind_counts':dict(counts),'distinct_certificate_kind_counts':dict(unique_counts),
         'native_tasks':len(tasks),'task_truth_counts':dict(Counter(truth.values())),
         'policy_route_and_memory_transitions_replayed':total,'budget_curve_points_recomputed':curve_count,
         'all_outcome_counts_agree':True,'all_budget_curves_agree':True,'all_cold_start_charges_agree':True,
         'all_per_task_native_caps_respected':True,'racr_to_fixed_modular_cpu_ratios_by_repetition':ratios,
         'scope':'Offline independent certificate arithmetic and trace/accounting replay; not an independent hardware timing experiment',
         'cpu_seconds':time.process_time()-start,'arms':arms}
    args.output.write_text(json.dumps(out,indent=2)+'\n')
    print(json.dumps({k:v for k,v in out.items() if k not in ('arms','trace_sha256')},indent=2))

if __name__=='__main__':main()
