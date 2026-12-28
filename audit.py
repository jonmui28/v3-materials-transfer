"""Recheck held-out identity, raw archive labels, acquisition order, switch scores, random controls and curves."""
from pathlib import Path
import json,hashlib
import numpy as np
from score import measure
from select_batch import update

root=Path(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def audit(work):
    import csv
    blind=np.load(work/'blind.npz')
    key=np.load(work/'key.npz')
    ids=blind['ids'].tolist()
    test=key['test_ids'].tolist()
    assert len(test)==1108 and len(ids)==4431 and not set(ids)&set(test)
    assert read(work/'manifest.json')==read(root/'split.json')
    def digest(values):return hashlib.sha256('\n'.join(values).encode()).hexdigest()
    assert digest(test)==read(root/'split.json')['holdout_commit']
    assert digest(ids)==read(root/'split.json')['pool_commit']
    with (root/'scores'/'grading.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    assert [r['material']for r in rows]==test
    np.testing.assert_array_equal([float(r['reference'])for r in rows],key['test_y'])
    prior=[]
    for step in range(1,6):
        frozen=read(root/'history'/f'{step}-locked.json')
        observed=read(root/'history'/f'{step}-observed.json')
        if prior:assert previous['next_policy']==frozen['policy']
        else:assert frozen['policy']=='blend'
        for row in frozen['picks']:
            assert row['id']==ids[row['index']] and row['formula']==blind['formulas'][row['index']]
        result=update(frozen,key['pool_y'][[v['index']for v in frozen['picks']]],prior)
        assert result['observed']==observed['observed']
        assert result['next_policy']==observed['next_policy']
        prior+=result['observed']
        previous=result
    assert [x['id'] for x in prior]==read(root/'scores'/'study-scores.json')['ids']
    for seed in range(101,111):
        picks=np.random.default_rng(seed).choice(len(ids),50,replace=False)
        assert [ids[i] for i in picks]==read(root/'scores'/f'{seed}-scores.json')['ids']
    assert measure(root)==read(root/'summary.json')
    print('Verified 1108 withheld outcomes, 50 sequential releases, 10 controls and stored forecasts.')
if __name__=='__main__':audit(Path.cwd())
