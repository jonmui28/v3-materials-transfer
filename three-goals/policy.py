"""Selection methods shared unchanged across goals. This module cannot read future measurements."""
import numpy as np
from scipy.stats import rankdata

methods={
    "lowest_mean":"Smallest arithmetic mean of forest, ridge, and boosting predictions.",
    "lowest_rf":"Smallest forest forecast.",
    "consensus":"Smallest maximum (least favorable) across the three predicted values.",
    "negative_tail":"Smallest mean minus one between-model standard deviation.",
    "spread":"Largest within-forest standard deviation.",
    "cross":"Largest standard deviation across the three model predictions.",
    "distance":"Largest standardized distance to the nearest historical training point.",
    "novel_spread":"Largest average percentile rank of distance and within-forest standard deviation.",
    "joint_extreme":"Smallest average of the forest and booster predictions."
}
def signals(blob):
    parts=np.column_stack([blob[k] for k in ('rf','ridge','boost')])
    return dict(lowest_mean=-parts.mean(axis=1),lowest_rf=-parts[:,0],consensus=-parts.max(axis=1),
                negative_tail=-parts.mean(axis=1)+parts.std(axis=1),spread=blob['spread'],
                cross=blob['cross'],distance=blob['distance'],
                novel_spread=(rankdata(blob['distance'])+rankdata(blob['spread']))/2,
                joint_extreme=-(parts[:,0]+parts[:,2])/2)

def diagnostic(records,criterion):
    if not records:
        return None
    last=records[-10:]
    y=np.array([r['y']for r in last])
    e=y-[r['rf']for r in last]
    metrics=dict(hits=int((y<=-.5).sum()),best=float(min(y)),mae=float(abs(e).mean()),
                 bias=float(e.mean()),large_errors=int((abs(e)>.25).sum()),
                 beating_best=sum(t<min([x['y']for x in records[:-10]],default=float('inf'))for t in y),
                 missed_hits=sum(r['mean']<=-.50<r['y']for r in last))
    return metrics[criterion]

def order(ids,scores,prior):
    return sorted((i for i,v in enumerate(ids)if v not in prior),key=lambda i:(-scores[i],ids[i]))
