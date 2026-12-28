"""Summarize the released sets and the archived comparison arms on the same ID space."""
import json
import re
from pathlib import Path
from statistics import mean,stdev
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from model import fractions

def read(path):
    return json.loads(path.read_bytes())

def chemistry(formulas):
    # Derive element order using single-element sentinels. Compare normalized
    # fractions, so permutations, formula multiples and polymorphs share a key.
    elements=sorted(set(re.findall(r'[A-Z][a-z]?', ''.join(formulas))))
    X=fractions(formulas+elements)
    groups={}
    for f,x in zip(formulas,X[:len(formulas)],strict=True):
        groups[f]=' '.join(f'{element}:{w:.10f}'for element,w in zip(elements,x,strict=True)if w>0)
    return groups

def compare(root):
    plan=read(root/'frozen.json')
    cutoff=plan['goal']['decision']['boundary']
    study=[]
    rounds=[]
    for i in range(1,6):
        lock=read(root/'batches'/f'{i}-locked.json')
        evidence=read(root/'batches'/f'{i}-observed.json')
        acquired=evidence['outcomes']
        assert len(acquired)==10
        assert [{k:v[k]for k in pick} for pick,v in zip(lock['picks'],acquired,strict=True)]==lock['picks']
        assert evidence['false_positives']==sum(v['score']<=cutoff<v['measured']for v in acquired)
        assert evidence['hits']==sum(v['measured']<=cutoff for v in acquired)
        assert evidence['predicted']==sum(v['score']<=cutoff for v in acquired)
        assert lock['policy']==('max' if lock['previous_false_positives']>5 else 'mean')
        if i>1:
            assert lock['previous_false_positives']==rounds[-1]['false_positives']
            assert rounds[-1]['next_rule']==lock['policy']
        study.extend(v['id'] for v in acquired)
        rounds.append(dict(batch=i,policy=lock['policy'],overlap_with_current_rf=len(set(v['id']for v in acquired)&set(lock['refit_rf_top10'])),
                           **{k:evidence[k] for k in ['hits','predicted','false_positives','next_rule']}))
    records=read(root/'archive_releases.json')
    formulas=[x['formula'] for x in records.values()]
    normalized=chemistry(formulas)
    histories=dict(discovery=study,previous=plan['previous'],fixed_rf=plan['fixed_initial_forest'],**plan['random_controls'])
    curves={}
    for tag,order in histories.items():
        assert len(set(order))==len(order)==50
        curve=[]
        for n in range(10,51,10):
            labels=[records[i]for i in order[:n]]
            liked=[r for r in labels if r['energy']<=cutoff]
            curve.append(dict(budget=n,hits=len(liked),eligible_formulas=len({normalized[r['formula']] for r in labels}),
                    hit_formulas=len({normalized[r['formula']]for r in liked}),minimum=min(r['energy']for r in labels),
                    mean_energy=mean(r['energy']for r in labels)))
        curves[tag]=curve
    assert set(records)==set().union(*map(set,histories.values()))
    controls=[curves[str(k)] for k in range(101,111)]
    baseline=[c[-1]['hits']for c in controls]
    score=curves['discovery'][-1]['hits']
    winner=min(study,key=lambda i:(records[i]['energy'],i))
    return dict(criterion_eV_per_atom=cutoff,rounds=rounds,trajectories=curves,
        best_id=winner,best_pick=records[winner],control_hits=baseline,uniform_mean=mean(baseline),
        uniform_sd=stdev(baseline),uniform_curve=[mean(c[n]['hits'] for c in controls)for n in range(5)],
        hit_gain=score-mean(baseline),more_than_uniform_runs=sum(score>x for x in baseline),
        vs_old=score-curves['previous'][-1]['hits'],vs_fixed=score-curves['fixed_rf'][-1]['hits'],
        common_with_previous=len(set(study)&set(plan['previous'])),
        common_with_fixed=len(set(study)&set(plan['fixed_initial_forest'])),
        frozen_mean_overlap=len(set(study)&set(read(root/'initial_mean.json'))))
if __name__=='__main__':
    base=Path(__file__).resolve().parent
    result=compare(base)
    assert result==read(base/'summary.json')
    print(json.dumps({k:v for k,v in result.items() if k!='trajectories'},indent=2))
