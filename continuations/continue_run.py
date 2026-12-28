"""Re-run one locked continuation using the original estimator and grader."""
import hashlib
import json
import runpy
import sys
from pathlib import Path
import numpy as np

def generate(ids,prefix,seed):
    remaining=[i for i in ids if i not in set(prefix)]
    assert len(remaining)==4411
    drawn=np.random.default_rng(seed).choice(remaining,30,replace=False).tolist()
    return prefix+drawn

if __name__=='__main__':
    plan=json.loads(Path('frozen.json').read_bytes())
    seed=int(sys.argv[1])
    for k in ['model.py','grade.py','blind.npz','key.npz']:
        assert hashlib.sha256(Path(k).read_bytes()).hexdigest()==plan['digests'][k]
    active=plan['original']
    order=active if seed==0 else generate(np.load('blind.npz')['ids'].tolist(),active[:20],seed)
    assert order==plan['orders'][str(seed)]
    assert len(set(order))==len(order)==50
    Path('order.json').write_text(json.dumps(order))
    sys.argv=['grade.py','study']
    runpy.run_path('grade.py',run_name='__main__')
    print('Scored from the identical training state through budget 50.')
