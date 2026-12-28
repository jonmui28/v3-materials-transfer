"""Independent historical replay, using the preprocessed tables in the current private directory."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys

import numpy as np

here=Path(__file__).resolve().parent
parent=here.parent
sys.path.insert(0,str(parent))
from acquire import read, released, select
from model import forecast
from assess import compare

def reproduce(profile):
    plan=read(here/'frozen.json')
    work=Path.cwd()
    data=np.load(work/'blind.npz')
    ids=data['ids'].tolist()
    assert len(set(ids))==4431 and not set(ids)&set(np.load(work/'key.npz')['test_ids'].tolist())
    assert hashlib.sha256('\n'.join(ids).encode()).hexdigest()==read(parent/'split.json')['pool_commit']
    assert read(work/'manifest.json')==read(parent/'split.json')
    assert plan['goal']['decision']['boundary']==-0.5
    assert plan['previous']==read(parent/'scores/study-scores.json')['ids']
    for k,order in plan['random_controls'].items():
        assert order==[ids[i]for i in np.random.default_rng(int(k)).choice(len(ids),50,replace=False)]
    history=[]
    for num in range(1,6):
        published=read(here/'batches'/f'{num}-locked.json')
        directory=work/f'wave{num}'
        directory.mkdir(exist_ok=True)
        hist=directory/'history.json'
        packet=[dict(id=t['id'],y=t['measured']) for t in history]
        hist.write_text(json.dumps(packet,indent=2)+'\n',encoding='utf-8')
        if profile:
            from cluster import locust
            ins=[work/'blind.npz',hist]+([work/'distance.npy'] if num>1 else [])
            outputs=['pool.npz','versions.json']+(['nearest.npy'] if num==1 else [])
            job=locust(profile,'discovery-low-'+str(num),'model.py',ins,outputs,[])
        else:
            forecast(data,packet)
            job=work
        if num==1:
            shutil.copyfile(job/'nearest.npy',work/'distance.npy')
        estimates=np.load(job/'pool.npz')
        if num==1:
            for k,score in [('fixed_initial_forest',estimates['rf']),('mean',np.array([estimates[t]for t in ['rf','ridge','boost']]).mean(axis=0))]:
                ranked=sorted(range(len(ids)),key=lambda j:(score[j],ids[j]))
                order=[ids[i]for i in ranked[:50]]
                assert order==(plan[k] if k!='mean' else read(here/'initial_mean.json'))
        choice=select(data,estimates,history,plan['goal'])
        assert [p['id'] for p in choice['picks']]==[p['id']for p in published['picks']]
        np.testing.assert_allclose([p['score']for p in choice['picks']],[p['score']for p in published['picks']],atol=1e-8,rtol=0)
        assert choice['policy']==published['policy']
        (directory/'locked.json').write_text(json.dumps(choice,indent=2))
        obs=released(choice,ids,np.load(work/'key.npz')['pool_y'],plan['goal']['decision']['boundary'])
        archived=read(here/'batches'/f'{num}-observed.json')
        assert obs['hits']==archived['hits']
        history.extend(obs['outcomes'])
        print('Checked batch',num,obs['hits'],flush=True)
    truth=np.load('key.npz')['pool_y']
    for mid,entry in read(here/'archive_releases.json').items():
        assert data['formulas'][ids.index(mid)]==entry['formula']
        assert truth[ids.index(mid)]==entry['energy']
    assert compare(here)==read(here/'summary.json')

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--profile',type=Path)
    reproduce(parser.parse_args().profile)
