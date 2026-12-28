"""Optional full refits in an isolated copy using the same original cohort files."""
from pathlib import Path
import argparse
import csv
import json
import shutil
import subprocess
import sys
import numpy as np

root=Path(__file__).resolve().parent
parent=root.parent
def reproduce(work,profile=None):
    from verify import verify,read
    assert verify()==read(root/'summary.json')
    files=[parent/'model.py',parent/'grade.py',work/'blind.npz',work/'key.npz',root/'frozen.json']
    base=work/'matched'
    base.mkdir(exist_ok=True)
    with (root/'predictions.csv').open() as stream:
        rows=list(csv.DictReader(stream))
    for tag in [0,*range(201,211)]:
        job=base/str(tag)
        job.mkdir(exist_ok=True)
        if profile:
            from research_factory import locust_python
            for f in files+[root/'continue_run.py']:
                shutil.copyfile(f,job/f.name)
            plan=job/'job.json'
            descriptor=dict(schema_version=1,plan_id='alloy-fixed-'+str(tag),
                  script='continue_run.py',inputs=[f.name for f in files],
                  args=[str(tag)],outputs=['scores.json','locked.npz'])
            plan.write_text(json.dumps(descriptor,indent=2)+'\n',encoding='utf-8')
            for action in ['approve','run']:
                locust_python.command(argparse.Namespace(job=plan,ssh_profile=profile,
                   phrase='APPROVE '+descriptor['plan_id'],locust_action=action))
            dest,=job.glob('locust-*')
        else:
            for f in files:
                shutil.copyfile(f,job/f.name)
            subprocess.run([sys.executable,str(root/'continue_run.py'),str(tag)],cwd=job,check=True)
            dest=job
        stored=read(root/'results'/f'{tag}.json')
        assert read(dest/'scores.json')['ids']==stored['ids']
        with np.load(dest/'locked.npz') as pred:
            for key,vector in pred.items():
                archived=[float(r[f'{tag}_{key}']) for r in rows]
                np.testing.assert_allclose(vector,archived,atol=1e-12,rtol=0)
        print('Passed',tag,flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--profile',type=Path)
    opts=parser.parse_args()
    reproduce(Path.cwd(),opts.profile)
