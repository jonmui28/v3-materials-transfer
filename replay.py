"""Full CPU reproduction. Run from an empty workspace next to a checkout. Requires local data from prepare.py."""
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
from model import forecast
from select_batch import select, update

source=Path(__file__).resolve().parent
read=lambda p:json.loads(p.read_bytes())

def replay(work):
    reference=read(source/'split.json')
    assert reference==read(work/'manifest.json')
    data=np.load(work/'blind.npz')
    key=np.load(work/'key.npz')
    ids=data['ids'].tolist()
    assert set(ids).isdisjoint(key['test_ids'].tolist())
    history=[]
    for n in range(1,6):
        lock=read(source/'history'/f'{n}-locked.json')
        receipt=read(source/'history'/f'{n}-observed.json')
        forecast(data,history)
        if n==1:shutil.copyfile('nearest.npy','distance.npy')
        with np.load('pool.npz') as signals:
            batch=select(data,signals,history)
        assert [x['id'] for x in batch['picks']]==[x['id']for x in lock['picks']],n
        # Before release, freeze the ordered selection, then reveal these ten outcomes only.
        (work/f'locked-{n}.json').write_text(json.dumps(batch,indent=2))
        values=key['pool_y'][[x['index']for x in batch['picks']]]
        observed=update(batch,values,history)
        np.testing.assert_allclose([v['y']for v in observed['observed']],[v['y']for v in receipt['observed']])
        assert observed['next_policy']==receipt['next_policy']
        history.extend(observed['observed'])
    order=[row['id'] for row in history]
    assert len(set(order))==50
    (work/'order.json').write_text(json.dumps(order))
    shutil.copyfile(source/'model.py','model.py')
    for tag in ['study',*map(str,range(101,111))]:
        subprocess.run([sys.executable,str(source/'grade.py'),tag],check=True)
        result=read(work/'scores.json')
        assert result['ids']==read(source/'scores'/f'{tag}-scores.json')['ids']
        for row,record in zip(result['curve'],read(source/'scores'/f'{tag}-scores.json')['curve'],strict=True):
            np.testing.assert_allclose(row['mae'],record['mae'],rtol=1e-7)
        print(tag,result['curve'][-1]['mae'],flush=True)

if __name__=='__main__':
    replay(Path.cwd())
