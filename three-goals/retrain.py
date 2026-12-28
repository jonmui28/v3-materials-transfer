"""Refit from released observations only. Coordinates local replay without live agent requests."""
from pathlib import Path
import argparse
import json
import shutil
import sys
import numpy as np

root=Path(__file__).resolve().parent
parent=root.parent
sys.path[:0]=[str(root),str(parent)]
from model import forecast
from audit_study import rollout,audit
from evaluate import read,TASKS

def run(profile):
    work=Path.cwd()
    audit()
    arrays=np.load(work/'blind.npz')
    cohort=read(parent/'split.json')
    assert read(work/'manifest.json')==cohort
    assert arrays['ids'].tolist()==read(root/'minimum'/'locked.json')['eligible']
    oracle=np.load(work/'key.npz')
    assert dict(zip(arrays['ids'].tolist(),oracle['pool_y'].tolist(),strict=True))==read(root/'oracle.json')
    def inputs(arm,step,history):
        directory=work/'waves'/arm/f'batch{step}'
        directory.mkdir(exist_ok=True,parents=True)
        hist=directory/'history.json'
        hist.write_text(json.dumps(history,indent=2)+'\n',encoding='utf-8')
        if profile:
            from cluster import locust
            sources=[work/'blind.npz',hist]+([work/'distance.npy'] if step>1 else [])
            outputs=['pool.npz','versions.json']+(['nearest.npy'] if step==1 else [])
            folder=locust(profile,'goals-'+arm+'-'+str(step),'model.py',sources,outputs,[])
        else:
            forecast(arrays,history)
            folder=work
        if not (work/'distance.npy').is_file():
            shutil.copyfile(folder/'nearest.npy',work/'distance.npy')
        shutil.copyfile(folder/'pool.npz',directory/'pool.npz')
        return directory/'pool.npz'
    for tag in TASKS:
        for ablation in (False,True):
            arm=tag+('-refit' if ablation else '')
            base=work/'results'/arm
            base.mkdir(exist_ok=True,parents=True)
            print(arm,len(rollout(tag,inputs,ablation,base)),flush=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('--profile',type=Path)
    run(cli.parse_args().profile)
