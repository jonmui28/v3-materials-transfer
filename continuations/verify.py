"""Audit the public per-material forecasts and matched budgets. Requires only Python and NumPy."""
import csv
import hashlib
import json
import math
from pathlib import Path
import numpy as np
from continue_run import generate

root=Path(__file__).resolve().parent
parent=root.parent
def read(path):
    return json.loads(path.read_bytes())

def verify():
    plan=read(root/'frozen.json')
    original=read(parent/'scores'/'study-scores.json')['ids']
    assert original==plan['original']
    for file in ['grade.py','model.py']:
        assert hashlib.sha256((parent/file).read_bytes()).hexdigest()==plan['digests'][file]
    numbers=[0,*range(201,211)]
    charges=[0,10,20,30,40,50]
    with (parent/'scores'/'grading.csv').open() as f:
        old=list(csv.DictReader(f))
    with (root/'predictions.csv').open() as f:
        new=list(csv.DictReader(f))
    ids=[r['material'] for r in old]
    assert len(set(ids))==len(new)==len(ids)==1108
    assert ids==[r['material']for r in new]
    y=np.array([float(row['reference']) for row in old])
    table=np.empty((11,6,len(ids)))
    released=[]
    for k,s in enumerate(numbers):
        chosen=plan['orders'][str(s)]
        grade=read(root/'results'/f'{s}.json')
        assert len(set(chosen))==len(chosen)==50
        assert not set(ids).intersection(chosen)
        assert chosen==grade['ids'] and chosen[:20]==original[:20]
        if s:released.extend(chosen[20:])
        assert [rec['budget']for rec in grade['curve']]==charges
        for n,b in enumerate(charges):
            actual=np.array([float(row[f'study_{b}'])for row in old])
            pred=np.array([float(row[f'{s}_{b}']) for row in new])
            if s==0 or b<=20:
                np.testing.assert_allclose(pred,actual,rtol=0,atol=1e-12)
            errors=pred-y
            table[k,n]=abs(errors)
            record=grade['curve'][n]
            np.testing.assert_allclose([abs(errors).mean(),np.sqrt(np.mean(errors**2)),errors.mean()],
                            [record['mae'],record['rmse'],record['bias']],rtol=0,atol=1.e-12)
    assert len(released)==300
    old=read(parent/'summary.json')
    a=table[0].mean(axis=1)
    r=table[1:].mean(axis=2)
    diffs=a[-1]-r[:,-1]
    advantage=-float(diffs.mean())
    full=old['uniform_mean']-old['final']
    assert abs(old['final']-a[-1])<1.e-12
    group={}
    for key,mask in [('nonpositive',y<=0),('low_positive',(y>0)&(y<=0.5)),('above_half',y>0.5)]:
        group[key]=dict(count=int(mask.sum()),shared20=float(table[0,2,mask].mean()),
                        active50=float(table[0,-1,mask].mean()),random50=float(table[1:,-1,mask].mean()))
    ranking=[dict(labels=b,study_mae=float(a[i]),control_mean=float(r[:,i].mean()),
                  control_min=float(r[:,i].min()),control_max=float(r[:,i].max()),
                  study_minus_mean=float(a[i]-r[:,i].mean()))for i,b in enumerate(charges[2:],2)]
    return dict(unit='eV/atom',test_n=len(ids),initial_ids=20,total_control_releases=len(released),
        distinct_control_ids=len(set(released)),overlap_with_tree_run=len(set(released)&set(original[20:])),
        curve=ranking,all_control_maes=r[:,-1].tolist(),differences=diffs.tolist(),
        study_wins=int((diffs<0).sum()),conditional_sd=float(np.std(diffs,ddof=1)),
        conditional_se=float(np.std(diffs,ddof=1)/math.sqrt(len(diffs))),
        tree_gain=float(a[2]-a[-1]),uniform_gain=float(a[2]-r[:,-1].mean()),
        matched_advantage=advantage,pct_lower=float(100*advantage/r[:,-1].mean()),
        earlier_end_to_end_advantage=full,ratio_of_margins=advantage/full,
        post_hoc_energy_groups=group)
if __name__=='__main__':
    result=verify()
    assert result==read(root/'summary.json')
    print(json.dumps(result,indent=2))
