"""Check the published raw evidence, update arithmetic, duplicate detection and endpoint counts offline."""
from pathlib import Path
import json
import sys
from statistics import median
import numpy as np
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent)]
from acquire import read, keys
from assess import compare

def audit(root):
    plan=read(root/'frozen.json')
    labels=read(root/'archive_releases.json')
    observed=[]
    for arm,result in plan['random_controls'].items():
        assert result==read(root.parent/'scores'/f'{arm}-scores.json')['ids']
    assert plan['previous']==read(root.parent/'scores'/'study-scores.json')['ids']
    for n in range(1,6):
        choice=read(root/'batches'/f'{n}-locked.json')
        obs=read(root/'batches'/f'{n}-observed.json')
        for k in keys:
            expected=median([r['measured']-r['prediction'][k] for r in observed])if observed else 0
            assert expected==choice['offset'][k]
        assert choice['eligible']==4431-len(observed)
        for v in obs['outcomes']:
            adjusted=[v['prediction'][k]+choice['offset'][k] for k in keys]
            pred=max(adjusted) if choice['policy']=='max' else sum(adjusted)/len(adjusted)
            assert abs(v['score']-pred)<1e-12
            assert v['predicted_hit']==(v['score']<=plan['goal']['decision']['boundary'])
            assert v['hit']==(v['measured']<=plan['goal']['decision']['boundary'])
            assert labels[v['id']]==dict(formula=v['formula'],energy=v['measured'])
        assert [p['id'] for p in choice['picks']]==[p['id']for p in sorted(choice['picks'],key=lambda r:(r['score'],r['id']))]
        observed+=obs['outcomes']
    assert len({p['id']for p in observed})==50
    assert compare(root)==read(root/'summary.json')
    print('Verified five declared batches, hit labels, corrections, release records and 12 comparison trajectories.')

if __name__=='__main__':
    audit(here)
