"""Translate the v3 design into deterministic batch choices before oracle release."""
import numpy as np
from model import fractions, rank, cdist

menu=['blend','random','distance','diversity','spread','cross']

def select(data,signals,prior):
    ids=data['ids'].tolist()
    composition=fractions(data['formulas'])
    alive=np.array([i for i,v in enumerate(ids) if v not in {h['id'] for h in prior}])
    step=len(prior)//10+1
    rng=np.random.default_rng(8100+step)
    scores={k:np.mean([h['contribution'][k]for h in prior]).item() if prior else 0. for k in menu}
    incumbent=prior[-1]['policy'] if prior else 'blend'
    policy=incumbent if scores[incumbent]==max(scores.values()) else max(menu,key=scores.get)
    med={k:float(np.median(signals[k][alive])) for k in ('distance','spread','cross')}
    special=(signals['distance']>med['distance'])&(signals['spread']<=med['spread'])
    batch=[]
    first=alive.copy()
    for position in range(10):
        m=len(alive)
        distance,spread,cross=(rank(signals[k][alive]) for k in ['distance','spread','cross'])
        diversity=rank(cdist(composition[alive],composition[[r['index'] for r in batch]],'cityblock').min(axis=1)/2) if batch else np.full(m,.5)
        blend=(distance+spread)/2
        if batch:
            blend=(blend+diversity)/2
        utilities=dict(blend=blend,random=np.full(m,.5),distance=distance,diversity=diversity,spread=spread,cross=cross)
        pos=int(rng.integers(m)) if policy=='random' or (policy=='diversity' and not batch) else int(np.argmax(utilities[policy]))
        idx=int(alive[pos])
        batch.append(dict(id=ids[idx],index=idx,formula=str(data['formulas'][idx]),policy=policy,
                   signals={k:float(signals[k][idx])for k in signals.files},
                   confident_far=bool(special[idx]),utilities={k:float(v[pos])for k,v in utilities.items()}))
        alive=np.delete(alive,pos)
    def coverage(indices):
        return float(cdist(composition[first],composition[indices],'cityblock').min(axis=1).mean()/2)
    return dict(round=step,available=int(len(first)),prior_scores=scores,policy=policy,
                medians=med,pool_confident_far=float(special[first].mean()),
                chemical_gap=coverage([b['index']for b in batch]),random_gap=coverage(rng.choice(first,10,replace=False)),
                picks=batch)

def update(batch,values,prior):
    result=[]
    for pick,y in zip(batch['picks'],values,strict=True):
        errors={k:float(y-pick['signals'][k]) for k in ['rf','ridge','boost']}
        result.append(dict(**pick,y=float(y),errors=errors))
    mean=np.mean([abs(row['errors']['rf']) for row in result])
    for row in result:
        row['contribution']={k:float((v-.5)*(abs(row['errors']['rf'])-mean)) for k,v in row['utilities'].items()}
    overall=prior+result
    scores={k:float(np.mean([h['contribution'][k]for h in overall]))for k in menu}
    inc=batch['policy']
    winner=inc if scores[inc]==max(scores.values()) else max(menu,key=scores.get)
    def summary(rows):
        if not rows:return {'n':0}
        return dict(n=len(rows),mae={k:float(np.mean([abs(h['errors'][k])for h in rows]))for k in ('rf','ridge','boost')},
                    mean_signed=float(np.mean([h['errors']['rf']for h in rows])))
    far=summary([r for r in result if r['confident_far']])
    other=summary([r for r in result if not r['confident_far']])
    trigger=None
    if far['n'] and other['n']:
        trigger=far['mae']['rf']>other['mae']['rf']
    return dict(round=batch['round'],policy=inc,observed=result,released=len(overall),
                proxy=scores,next_policy=winner if len(overall)<50 else None,
                confident_far=far,other=other,spread_failure_trigger=trigger,batch=summary(result),
                pool_confident_far=batch['pool_confident_far'],unique_formulas=len(set(r['formula']for r in result)),
                mean_distance_to_batch=batch['chemical_gap'],random_distance=batch['random_gap'])
