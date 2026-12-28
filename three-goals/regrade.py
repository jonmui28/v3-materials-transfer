"""Full optional retraining audit of the published prediction vectors. Run after preparing the parent dataset."""
from pathlib import Path
import csv
import json
import subprocess
import sys
import numpy as np

base=Path(__file__).resolve().parent
parent=base.parent
sys.path.insert(0,str(parent))
from evaluate import score,read
def run():
    inputs=Path.cwd()
    assert read(inputs/'manifest.json')==read(parent/'split.json')
    assert score(base)==read(base/'summary.json')
    with (base/'predictions.csv').open()as f:
        rows=list(csv.DictReader(f))
    key=np.load(inputs/'key.npz')
    assert [r['id']for r in rows]==key['test_ids'].tolist()
    np.testing.assert_array_equal([float(row['actual']) for row in rows],key['test_y'])
    paths=read(base/'trajectories.json')
    draw=read(base/'orders.json')
    jobs={'active':{k:v for k,v in paths.items()if not k.endswith('-frozen')},
          'frozen':{k[:-7]:v for k,v in paths.items()if k.endswith('-frozen')}}
    for block in range(10):
        jobs['null'+str(block)]={str(i):draw[str(i)]for i in range(block*10,10*(block+1))}
    for tag,orders in jobs.items():
        work=inputs/'scores'/tag
        work.mkdir(exist_ok=True,parents=True)
        file=work/'orders.json'
        file.write_text(json.dumps(orders,indent=2)+'\n',encoding='utf-8')
        files=[parent/'model.py',inputs/'blind.npz',inputs/'key.npz',file]
        import shutil
        for p in files:shutil.copyfile(p,work/p.name)
        subprocess.run([sys.executable,str(base/'score_worker.py')],cwd=work,check=True)
        destination=work
        pred=np.load(destination/'predictions.npz')
        for k in orders:
            column=('seed_'+k if tag.startswith('null') else k+'-frozen' if tag=='frozen' else k)
            np.testing.assert_allclose(pred[k],[float(r[column])for r in rows],rtol=0,atol=1e-9)
        print('verified',tag,flush=True)

if __name__=='__main__':
    run()
