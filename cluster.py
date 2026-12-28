"""Alternate job runner for the exact v3 Locust Python profile. Use inside a private copy of the workspace."""
import argparse
import hashlib
import json
import shutil
from pathlib import Path
from research_factory import locust_python
from select_batch import select, update
import numpy as np

def store(p,value):
    raw=(json.dumps(value,indent=2,allow_nan=False)+'\n').encode()
    p.parent.mkdir(exist_ok=True,parents=True)
    if p.exists():
        assert p.read_bytes()==raw
    else:
        with p.open('xb') as f:
            f.write(raw)

def locust(profile,plan,script,inputs,outputs,args):
    base=Path('jobs')/plan
    base.mkdir(parents=True,exist_ok=True)
    sources=[Path(__file__).resolve().parent/script,*inputs]
    for f in sources:
        dest=base/f.name
        if dest.exists():
            assert dest.read_bytes()==f.read_bytes()
        else:
            shutil.copyfile(f,dest)
    job=base/'job.json'
    store(job,dict(schema_version=1,plan_id=plan,script=script,inputs=[p.name for p in inputs],args=args,outputs=outputs))
    for action in ['approve','run']:
        locust_python.command(argparse.Namespace(job=job,ssh_profile=profile,phrase='APPROVE '+plan,locust_action=action))
    result,=base.glob('locust-*')
    receipt=json.loads((result/'_receipt.json').read_bytes())
    for name in outputs:
        assert hashlib.sha256((result/name).read_bytes()).hexdigest()==receipt['outputs'][name]
    return result

def run(profile):
    data=np.load('blind.npz')
    history=[]
    for i in range(1,6):
        prior=Path(f'wave{i}')/'history.json'
        store(prior,history)
        delta=Path('distance.npy')
        result=locust(profile,'transfer-wave-'+str(i),'model.py',[Path('blind.npz'),prior]+([delta]if i>1 else []),
                      ['pool.npz','versions.json']+(['nearest.npy'] if i==1 else []),[])
        if i==1:
            shutil.copyfile(result/'nearest.npy',delta)
        selected=select(data,np.load(result/'pool.npz'),history)
        selected['hash']=hashlib.sha256((result/'pool.npz').read_bytes()).hexdigest()
        store(Path('history')/f'{i}-locked.json',selected)
        subset=[s['index'] for s in selected['picks']]
        record=update(selected,np.load('key.npz')['pool_y'][subset],history)
        store(Path('history')/f'{i}-observed.json',record)
        history.extend(record['observed'])
    store(Path('order.json'),[r['id'] for r in history])
    for seed in ['study',*map(str,range(101,111))]:
        inputs=[Path(__file__).resolve().parent/'model.py',Path('blind.npz'),Path('key.npz')]
        if seed=='study':inputs.append(Path('order.json'))
        result=locust(profile,'mp-score-'+seed,'grade.py',inputs,['scores.json','locked.npz'],[seed])
        for file in ['scores.json','locked.npz']:
            Path('scores').mkdir(exist_ok=True)
            shutil.copyfile(result/file,Path('scores')/(seed+'-'+file))
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--profile',type=Path,required=True)
    run(parser.parse_args().profile)
