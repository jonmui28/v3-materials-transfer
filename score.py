"""Calculate all headline numbers from per-structure forecasts, independently of the job's metric code."""
import csv
import json
import math
from pathlib import Path
import numpy as np

def measure(root):
    data=root/'scores'
    with (data/'grading.csv').open() as src:
        rows=list(csv.DictReader(src))
    assert len(rows)==len({r['material']for r in rows})==1108
    truth=np.array([float(row['reference']) for row in rows])
    def err(key):
        return np.array([float(row[key]) for row in rows])-truth
    def curve(seed):
        result=json.loads((data/f'{seed}-scores.json').read_bytes())
        assert len(set(result['ids']))==len(result['ids'])==50
        assert set(result['ids']).isdisjoint(row['material'] for row in rows)
        for entry in result['curve']:
            e=err(f"{seed}_{entry['budget']}")
            np.testing.assert_allclose([abs(e).mean(),(e@e/len(e))**0.5,e.mean()],
                                    [entry['mae'],entry['rmse'],entry['bias']],rtol=1e-10)
        return result['curve']
    study=curve('study')
    controls=[curve(s)for s in range(101,111)]
    first=study[0]['mae']
    last=study[-1]['mae']
    baseline=np.array([c[-1]['mae'] for c in controls])
    dif=last-baseline
    groups={}
    for title,mask in [('positive',truth>0),('zero_or_negative',truth<=0),('above_half',truth>0.5)]:
        if not mask.any():continue
        groups[title]={'n':int(mask.sum()),'original':float(np.mean(abs(err('study_0')[mask]))),
             'active':float(np.mean(abs(err('study_50')[mask]))),
             'random':float(np.mean([abs(err(str(s)+'_50')[mask]).mean()for s in range(101,111)]))}
    return dict(n=len(rows),initial=first,final=last,final_rmse=study[-1]['rmse'],signed_error=study[-1]['bias'],
        uniform_mean=baseline.mean().item(),uniform_sd=baseline.std(ddof=1).item(),
        difference=dif.mean().item(),sd_difference=dif.std(ddof=1).item(),
        conditional_se=float(dif.std(ddof=1)/math.sqrt(len(dif))),wins=int((dif<0).sum()),
        reduction_pct=float(100*(1-last/baseline.mean())),
        control_scores=baseline.tolist(),paired_differences=dif.tolist(),
        rounds=[dict(budget=point['budget'],mae=point['mae'],
          random=np.mean([c[k]['mae'] for c in controls]).item() if point['budget'] else first)
          for k,point in enumerate(study,start=-1)],diagnostic_by_true_energy=groups)
if __name__=='__main__':
    report=measure(Path(__file__).resolve().parent)
    print(json.dumps(report,indent=2))
