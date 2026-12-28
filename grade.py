"""Run only after all five policy batches have been frozen. No control measurements are returned to agents."""
import runpy
model = runpy.run_path('model.py')
fit, prepare = model['fit'], model['prepare']
import sys
import json
import numpy as np
from pathlib import Path
data=np.load('blind.npz')
truth=np.load('key.npz')
labels=truth['pool_y']
test=truth['test']
target=truth['test_y']
ids=data['ids'].tolist()
if sys.argv[1]=='study':
    order=[ids.index(i) for i in json.loads(Path('order.json').read_bytes())]
    sizes=[0,10,20,30,40,50]
else:
    order=np.random.default_rng(int(sys.argv[1])).choice(len(ids),50,replace=False).tolist()
    sizes=[10,20,30,40,50]
assert len(order)==len(set(order))==50
curves=[]
preds={}
for n in sizes:
    idx=order[:n]
    x,y,q,means=prepare(data,idx,labels[idx])
    rf=fit(x,y)
    pred=rf.predict(np.where(np.isnan(test),means,test))
    error=pred-target
    curves.append({'budget':n,'mae':float(np.mean(abs(error))),'rmse':float(np.sqrt(np.mean(error**2))),
                   'bias':float(np.mean(error))})
    preds[str(n)]=pred
    del rf
Path('scores.json').write_text(json.dumps(dict(curve=curves,ids=[ids[i] for i in order]),indent=2))
np.savez_compressed('locked.npz',**preds)
