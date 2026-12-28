"""Replay goals, ranks, switches and oracle releases; verify endpoint scores without agents."""
import hashlib
import json
from pathlib import Path
import numpy as np
from research_factory.selection import SelectionRecord
from research_factory.scientific_goal import goal_context, goal_constraints
from policy import diagnostic,order,signals
from evaluate import read,score,TASKS

base=Path(__file__).resolve().parent
study=base.parent
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def rollout(task,inputs,refit_only=False,work=None):
    """Supply only descriptors and released observations to the selector."""
    protocol=read(base/'protocol.json')
    root=base/task
    spec=SelectionRecord.model_validate(read(root/'locked.json'))
    trace=read(next(root.rglob('design.json')))
    if 'scientific_goal' not in trace:
        # Initial live packets carried the serialized objective in the request constraints.
        trace['scientific_goal']=spec.goal.model_dump(exclude_none=True)
    assert spec.goal.model_dump(exclude_none=True)==goal_context(root)['scientific_goal']
    assert goal_constraints(goal_context(root))[0] in trace['request']['constraints']
    assert spec==SelectionRecord.from_review(trace,spec.eligible,spec.frozen_order)
    assert spec.fingerprint()==protocol['plans'][task]
    arm=task+('-refit' if refit_only else '')
    assert digest(root/'research-factory.toml')==protocol['goal_files'][task]
    assert digest(base/'policy.py')==protocol['implementation']
    rule=spec.design.selection_plan
    db=read(base/'oracle.json')
    batch_log=base/arm/'evidence'
    history=[]
    universe=spec.eligible
    for i in range(1,6):
        lock=read(batch_log/f'{i}-locked.json')
        acquired=[v['id']for v in history]
        signal=diagnostic(history,rule.evidence)
        decision=spec.choose(acquired,signal,protocol['plans'][task])
        if refit_only:
            decision.update(method=rule.first_method)
        assert lock['choice']==decision
        packet=inputs(arm,i,[dict(id=v['id'],y=v['y'])for v in history])
        with np.load(packet)as blob:
            utility=signals(blob)[decision['method']]
            eligible_scores=order(universe,utility,set(acquired))
            indices=eligible_scores[:10]
            if i==1:assert [universe[j] for j in eligible_scores[:50]]==spec.frozen_order
            assert [universe[j]for j in indices]==[v['id']for v in lock['picks']]
            np.testing.assert_allclose([utility[j]for j in indices],[v['score']for v in lock['picks']],rtol=1e-10,atol=1e-10)
            np.testing.assert_allclose(blob['rf'][indices],[v['rf']for v in lock['picks']],rtol=1e-10,atol=1e-10)
        if work:
            (work/f'locked-{i}.json').write_text(json.dumps(lock,indent=2))
        packet=read(batch_log/f'{i}-release.json')
        assert packet['rows']==[dict(**row,y=db[row['id']])for row in lock['picks']]
        history+=packet['rows']
    assert [o['id']for o in history]==read(base/'trajectories.json')[arm]
    assert len(set(r['id']for r in history))==50
    return [r['id'] for r in history]

def audit():
    design_ids=read(base/'protocol.json')['plans']
    assert set(design_ids)==set(TASKS)
    outcomes=read(base/'oracle.json')
    assert len(outcomes)==4431
    for t in TASKS:
        record=read(next((base/t).rglob('design.json')))
        assert record['status']=='ready_for_review'
        assert all(call['web_search']=='disabled'for call in record['invocations'])
        spec=SelectionRecord.model_validate(read(base/t/'locked.json'))
        assert spec.fingerprint()==design_ids[t]
        assert spec.goal.model_dump(exclude_none=True)==goal_context(base/t)['scientific_goal']
        assert [x['id']for x in read(base/t/'evidence/1-locked.json')['picks']]==spec.frozen_order[:10]
        for leaf in [t,t+'-refit']:
            records=[]
            for i in range(1,6):
                law=spec.design.selection_plan
                expected=spec.choose([r['id']for r in records],diagnostic(records,law.evidence),design_ids[t])
                if leaf!=t:
                    expected.update(method=law.first_method)
                lock=read(base/leaf/'evidence'/f'{i}-locked.json')
                release=read(base/leaf/'evidence'/f'{i}-release.json')
                assert lock['choice']==expected and len(lock['picks'])==10
                assert release['rows']==[dict(**v,y=outcomes[v['id']])for v in lock['picks']]
                records.extend(release['rows'])
            assert [r['id']for r in records]==read(base/'trajectories.json')[leaf]
        for seed,material_ids in read(base/'orders.json').items():
            expected=[spec.eligible[i]for i in np.random.default_rng(int(seed)).permutation(4431)[:50]]
            assert material_ids==expected
    assert score(base)==read(base/'summary.json')
    print('Verified all goals, precommitted controls, decisions and endpoint results.')

if __name__=='__main__':audit()
