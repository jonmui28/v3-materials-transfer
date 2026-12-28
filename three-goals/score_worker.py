"""Retrospective scorer, separate from all acquisition workers and agents."""
import json
import runpy
from pathlib import Path
import numpy as np

def grade():
    model=runpy.run_path('model.py')
    data=np.load('blind.npz')
    oracle=np.load('key.npz')
    pool=data['ids'].tolist()
    grade_ids=oracle['test_ids'].tolist()
    assert len(set(grade_ids))==1108 and not set(pool)&set(grade_ids)
    tasks=json.loads(Path('orders.json').read_bytes())
    scores={}
    forecasts={}
    for label,order in tasks.items():
        assert len(set(order))==len(order)==50 and set(order)<=set(pool)
        chosen=[pool.index(k) for k in order]
        values=oracle['pool_y'][chosen]
        x,y,q,mu=model['prepare'](data,chosen,values)
        clf=model['fit'](x,y)
        test=oracle['test']
        pred=clf.predict(np.where(np.isnan(test),mu,test))
        assert np.isfinite(pred).all()
        scores[label]=dict(mae=float(np.abs(pred-oracle['test_y']).mean()),minimum=float(values.min()),
                           hits=int((values<=-.5).sum()))
        forecasts[label]=pred
        del clf
    Path('scores.json').write_text(json.dumps(scores,indent=2,allow_nan=False))
    np.savez_compressed('predictions.npz',**forecasts)
if __name__=='__main__':
    grade()
