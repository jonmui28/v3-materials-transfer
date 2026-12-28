"""Build an isolated replay from the archived tabulations. No published forecasts enter the model."""
import ast
import hashlib
import json
import sys
from pathlib import Path
from zipfile import ZipFile

import numpy as np
import pandas as pd

def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()

def run(root, archive, methods):
    cols = next(ast.literal_eval(n.value) for n in ast.parse(methods.read_text(encoding="utf-8-sig")).body
                if isinstance(n,ast.Assign) and getattr(n.targets[0],'id',None)=='important_features')
    assert len(set(cols))==len(cols)==90
    with ZipFile(archive) as z:
        def table(name,keys):
            return pd.read_csv(z.open('data/'+name+'.csv'),usecols=keys)
        historical=table('megnet_273feat',['id','e_form']+cols).set_index('id').sort_index()
        later=table('MP_alloys_2021.11.10_273feat',['material_id','formula_pretty','formation_energy_per_atom']+cols).set_index('material_id')
        mapped=set(table('megnet_updated_id_MP21',['id_MP21']).id_MP21)
    assert historical.index.is_unique and later.index.is_unique
    new=later.loc[~later.index.isin(mapped)].sort_index()
    print('Rows:',len(historical),len(later),len(new),len(set(new.index)&set(historical.index)),flush=True)
    assert len(new)==5539 and len(historical)==69239
    assert not set(new.index)&set(historical.index)
    # Assign by material ID before reading the energy column. Multiple polymorphs may share a formula.
    order=sorted(new.index,key=lambda mid:digest('v3-onset-321|'+mid))
    grade=order[:1108]
    pool=sorted(order[1108:])
    x=historical[cols].to_numpy(float)
    y=historical.e_form.to_numpy(float)
    q=new.loc[pool,cols].to_numpy(float)
    test=new.loc[grade,cols].to_numpy(float)
    for a in [x,q,test]:assert not np.isinf(a).any()
    assert all(np.isfinite(a).all()for a in [y,new.formation_energy_per_atom])
    np.savez_compressed(root/'blind.npz',x=x,y=y,q=q,ids=np.array(pool),formulas=new.loc[pool,'formula_pretty'].to_numpy(str))
    np.savez_compressed(root/'key.npz',pool_y=new.loc[pool,'formation_energy_per_atom'].to_numpy(float),
                        test=test,test_y=new.loc[grade,'formation_energy_per_atom'].to_numpy(float),test_ids=np.array(grade))
    manifest=dict(historical=len(x),new=len(new),pool=len(q),reserved=len(test),pool_commit=digest('\n'.join(pool)),
                  holdout_commit=digest('\n'.join(grade)),features=cols,overlap_mapped=len(later)-len(new),
                  cross_release_id_overlap=len(set(new.index)&set(historical.index)),
                  missing_train=int(np.isnan(x).sum()),missing_pool=int(np.isnan(q).sum()))
    (root/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n',encoding='utf-8')
    print('staged', (root/'blind.npz').stat().st_size,flush=True)

if __name__=='__main__':
    run(Path.cwd(),Path(sys.argv[1]),Path(sys.argv[2]))
