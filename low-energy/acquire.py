"""Execute the accepted v3 design without access to the archive of held-out energies."""
import json
import numpy as np
from pathlib import Path

keys=('rf','ridge','boost')

def read(p):
    return json.loads(p.read_bytes())

def select(data,signals,history,goal):
    rule=goal['decision']
    assert (rule['kind'],rule['tie'],rule['tolerance'])==('threshold','below',0)
    limit=rule['boundary']
    ids=data['ids'].tolist()
    assert len(set(ids))==len(ids)==4431
    past={h['id'] for h in history}
    assert len(past)==len(history) and not len(past)%10 and len(past)<50
    prev=history[-10:]
    bad=sum(h['score']<=limit<h['measured'] for h in prev)
    policy='max' if bad>5 else 'mean'
    offset={k:float(np.median([h['measured']-h['prediction'][k]for h in history])) if history else 0. for k in keys}
    pred=np.column_stack([signals[k] for k in keys])
    assert pred.shape==(4431,3) and np.isfinite(pred).all()
    values=pred+np.array(list(offset.values()))
    scores=values.max(axis=1) if policy=='max' else values.mean(axis=1)
    eligible=[i for i,mid in enumerate(ids) if mid not in past]
    order=sorted(eligible,key=lambda i:(scores[i],ids[i]))
    rf=sorted(eligible,key=lambda i:(pred[i,0],ids[i]))
    picks=[]
    for i in order[:10]:
        picks.append(dict(id=ids[i],formula=str(data['formulas'][i]),prediction={k:float(signals[k][i]) for k in keys},
                 score=float(scores[i]),predicted_hit=bool(scores[i]<=limit)))
    return dict(batch=len(past)//10+1,policy=policy,previous_false_positives=bad,offset=offset,
                picks=picks,refit_rf_top10=[ids[i]for i in rf[:10]],eligible=len(eligible))

def released(locked,ids,energies,threshold):
    rows=[]
    for row in locked['picks']:
        y=float(energies[ids.index(row['id'])])
        assert np.isfinite(y)
        rows.append(dict(**row,measured=y,hit=y<=threshold))
    mistakes=sum(r['predicted_hit'] and not r['hit'] for r in rows)
    return dict(batch=locked['batch'],outcomes=rows,hits=sum(r['hit']for r in rows),
        predicted=sum(r['predicted_hit'] for r in rows),false_positives=mistakes,
        next_rule=('max' if mistakes>5 else 'mean') if locked['batch']<5 else None)
