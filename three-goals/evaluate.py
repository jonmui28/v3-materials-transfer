"""Offline audit of all trajectory scores with no optimizer, agent or archive access."""
from pathlib import Path
import csv
import json
from statistics import mean,median,stdev
from itertools import combinations

ROOT=Path(__file__).resolve().parent
TASKS=('screen','minimum','accuracy')
def read(p):
    return json.loads(p.read_bytes())

def score(root):
    plan=read(root/'protocol.json')
    orders=read(root/'trajectories.json')
    material=read(root/'oracle.json')
    grades=read(root/'measures.json')
    cohort=read(root.parent/'split.json')
    assert cohort['pool']==4431 and cohort['reserved']==1108
    assert len(orders)==len(grades)==9
    study={}
    for tag,chosen in orders.items():
        assert len(set(chosen))==len(chosen)==50
        labels=[material[mid]for mid in chosen]
        measured=grades[tag]
        assert min(labels)==measured['minimum']
        assert sum(v<=-.5 for v in labels)==measured['hits']
        path=[]
        for cost in range(10,51,10):
            part=labels[:cost]
            path.append(dict(labels=cost,hits=sum(v<=-.5 for v in part),minimum=min(part)))
        best=min(chosen,key=lambda id_:(material[id_],id_))
        study[tag]=dict(**measured,best=best,progress=path)
    for task in TASKS:
        initial=read(root/task/'locked.json')
        assert initial['frozen_order']==orders[task+'-frozen']
        assert initial['goal']['selection']['budget']==50
        assert initial['design']['primary_metric']==initial['goal']['selection']['metric']
        assert len(set(initial['eligible']))==4431 and set(orders[task])<=set(initial['eligible'])
        assert orders[task][:10]==orders[task+'-frozen'][:10]
        assert orders[task][:10]==orders[task+'-refit'][:10]
    with (root/'predictions.csv').open() as f:
        rows=list(csv.DictReader(f))
    assert len({r['id'] for r in rows})==len(rows)==1108
    assert not set(initial['eligible']) & {r['id']for r in rows}
    for tag in orders:
        mae=mean(abs(float(r[tag])-float(r['actual'])) for r in rows)
        assert abs(mae-grades[tag]['mae'])<1e-11
    controls=read(root/'controls.json')
    locked=read(root/'orders.json')
    assert len(locked)==1000
    for s,values in locked.items():
        assert len(set(values))==len(values)==50 and set(values)<=set(initial['eligible'])
        y=[material[x]for x in values]
        assert min(y)==controls[s]['minimum'] and sum(x<=-.5 for x in y)==controls[s]['hits']
        if int(s)<100:
            mae=mean(abs(float(r['seed_'+s])-float(r['actual'])) for r in rows)
            assert abs(mae-controls[s]['mae'])<1e-11
    metrics=dict(screen='hits',minimum='minimum',accuracy='mae')
    benchmarks={}
    for t,key in metrics.items():
        total={'screen':10,'minimum':1000,'accuracy':100}[t]
        block=[controls[str(seed)][key]for seed in (range(101,111)if t=='screen'else range(total))]
        sign=1 if t=='screen' else -1
        primary=study[t][key]
        successes=[arm for arm in TASKS if sign*study[arm][key]==max(sign*study[u][key]for u in TASKS)]
        benchmarks[t]=dict(metric=key,winners=successes,own_rank=1+sum(sign*study[arm][key]>sign*primary for arm in TASKS),
            improvement_over_frozen=sign*(primary-study[t+'-frozen'][key]),
            improvement_over_refit_only=sign*(primary-study[t+'-refit'][key]),
            shared_with_frozen=len(set(orders[t])&set(orders[t+'-frozen'])),
            shared_with_refit=len(set(orders[t])&set(orders[t+'-refit'])),
            random=dict(n=total,mean=mean(block),median=median(block),sd=stdev(block),minimum=min(block),
                        maximum=max(block),wins=sum(sign*primary>sign*b for b in block),ties=block.count(primary)))
    overlaps={a+'-'+b:len(set(orders[a])&set(orders[b])) for a,b in combinations(TASKS,2)}
    return dict(results=study,benchmarks=benchmarks,overlap=overlaps)

if __name__=='__main__':
    data=score(ROOT)
    assert data==read(ROOT/'summary.json')
    print('Verified the ordered queries, ten screening controls, 1000 energy controls and 109 forecast vectors.')
    for arm in TASKS:
        print(arm,data['results'][arm],data['benchmarks'][arm])
