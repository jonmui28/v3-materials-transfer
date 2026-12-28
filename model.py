import json
import os
import re
import sys
from pathlib import Path
import numpy as np
from scipy.spatial.distance import cdist
from scipy.stats import rankdata
from sklearn.ensemble import RandomForestRegressor, HistGradientBoostingRegressor
from sklearn.linear_model import Ridge
import sklearn

def fit(x,y):
    return RandomForestRegressor(n_estimators=32, max_features=0.3,random_state=17,
                                 n_jobs=1).fit(x,y)

def scale(x,mu,sd):
    return (x-mu)/sd

def fractions(formulas):
    def parse(s):
        stack=[{}]
        tokens=re.findall(r'[A-Z][a-z]?|\(|\)|\d+\.?\d*',s)
        assert ''.join(tokens)==s,s
        i=0
        while i<len(tokens):
            t=tokens[i]
            i+=1
            if t=='(':
                stack.append({})
                continue
            sub=stack.pop() if t==')' else {t:1}
            weight=1.
            if i<len(tokens) and tokens[i][0].isdigit():
                weight=float(tokens[i])
                i+=1
            for el,count in sub.items():
                stack[-1][el]=stack[-1].get(el,0)+weight*count
        assert len(stack)==1 and stack[0]
        return stack[0]
    values=[parse(f) for f in formulas]
    elements=sorted(set().union(*values))
    a=np.array([[r.get(el,0) for el in elements]for r in values])
    return a/a.sum(axis=1,keepdims=True)

def rank(x):
    if len(x)==1:
        return np.asarray([0.5])
    return (rankdata(x)-1)/(len(x)-1)

def prepare(data,picked,labels):
    x,y,q=(data[k] for k in ['x','y','q'])
    train=np.vstack([x,q[picked]])
    mu=np.nanmean(train,axis=0)
    assert np.isfinite(mu).all()
    return np.where(np.isnan(train),mu,train),np.r_[y,labels],np.where(np.isnan(q),mu,q),mu

def forecast(data,history):
    ids=data['ids'].tolist()
    chosen=[ids.index(row['id'])for row in history]
    labels=[row['y'] for row in history]
    assert len(set(chosen))==len(chosen)
    x,y,q,mu=prepare(data,chosen,labels)
    forest=fit(x,y)
    dist_path=Path('distance.npy')
    center=np.nanmean(data['x'],axis=0)
    dev=np.nanstd(np.where(np.isnan(data['x']),center,data['x']),axis=0)
    dev[dev==0]=1
    if not dist_path.exists():
        old=scale(x[:len(data['x'])],center,dev)
        distances=[]
        for chunk in np.array_split(scale(q,center,dev),100):
            d=chunk@old.T
            d*=-2.
            d+=np.sum(chunk**2,axis=1)[:,None]
            d+=np.sum(old**2,axis=1)[None,:]
            distances.extend(np.sqrt(np.maximum(d.min(axis=1),0)))
        np.save('nearest.npy',distances)
    else:
        distances=np.load(dist_path)
    z=scale(x,center,dev)
    new=scale(q,center,dev)
    ridge=Ridge(alpha=1.0).fit(z,y).predict(new)
    boost=HistGradientBoostingRegressor(max_iter=100,max_depth=3,learning_rate=0.1,
               early_stopping=False,random_state=17).fit(z,y).predict(new)
    pred=np.vstack([tree.predict(q) for tree in forest.estimators_])
    mean=pred.mean(axis=0)
    np.savez_compressed('pool.npz',rf=mean,ridge=ridge,boost=boost,distance=distances,
        spread=pred.std(axis=0),cross=np.std([mean,ridge,boost],axis=0))
    Path('versions.json').write_text(json.dumps(dict(python=sys.version.split()[0],sklearn=sklearn.__version__,numpy=np.__version__)))

if __name__=='__main__':
    forecast(np.load('blind.npz'),json.loads(Path('history.json').read_text()))
