"""Live, web-disabled v3 reasoning over released evidence, with portable request and response records."""
import json
from pathlib import Path
from research_factory.model_roles import invoke_role
from research_factory.scientific_goal import goal_context
from select_batch import menu

def load(path):
    return json.loads(path.read_bytes())

def call(root,key,role,packet):
    filename=root/'roles'/(key+'.json')
    filename.parent.mkdir(parents=True,exist_ok=True)
    if filename.exists():
        trace=load(filename)
        assert trace['input']==packet
        return trace['answer']
    log={'historical':True}
    response=invoke_role(role,packet,log)
    log.pop('raw_response',None)
    assert log['web_search']=='disabled'
    with filename.open('x',encoding='utf-8')as stream:
        json.dump({'trace':log,'input':packet,'answer':response},stream,ensure_ascii=False,indent=2)
    return response

def snapshot(root,n,grade=None):
    records=[]
    for b in range(1,n+1):
        release=load(root/'history'/f'{b}-observed.json')
        obs=release.pop('observed')
        release['results']=[{'id':x['id'],'formula':x['formula'],'y':x['y'],'prediction':x['signals']['rf'],
               'margins':x['errors'],'utilities':x['utilities']} for x in obs]
        records.append(dict(id=f'B{b}',kind='measurement',details=release))
    context={**goal_context(root),'design':load(root/'revised.json')['answer'],
        'notes':'Current errors are from deliberately acquired compounds. mean_signed uses DFT minus forecast. Proxy is a descriptive error alignment. The locked switch rule has been implemented. Identify a prediction you would change or keep and what a later measurement would challenge. Be concise, max four findings. Cite evidence IDs from this packet. All input descriptors are preselected. No access to future labels or grading data until the end.'}
    actions=[]
    if n<5:
        actions=[dict(id=a,description='Select ten by '+a,measurement_cost=10,parameters={'policy':a})for a in menu]
    if grade:
        records.append(dict(id='G',kind='comparison',details=grade))
        context['grading']='Final scoring is complete. Assess the actual result, quantify effects and limitations. Report counterevidence, adoption versus repeated random sampling and one discriminating follow-up for a new budget. The causal mechanism is uncertain.'
    return dict(schema_version=1,source='replay',question=load(root/'request.json')['question'],
           remaining_measurements=50-10*n,context=context,evidence=records,actions=actions)

def discuss(root,n,grade=None):
    prefix='final' if grade else f'after-{n}'
    evidence=snapshot(root,n,grade)
    analysis=review=None
    for i in ([1,2,3,4] if n in (3,5) else [1,2]):
        analysis=call(root,f'{prefix}-{i}-analysis','results_analyst',dict(snapshot=evidence,previous_analysis=analysis,previous_review=review))
        review=call(root,f'{prefix}-{i}-review','results_analysis_reviewer',dict(snapshot=evidence,analysis=analysis))
        print(prefix,i,review['verdict'],flush=True)
        if review['verdict']=='accept':
            decision=call(root,prefix+'-decision','next_step_proposer',dict(snapshot=evidence,analysis=analysis,analysis_review=review,revision=None,open_proposals=False))
            print(prefix,str(decision['decision'].get('target')),flush=True)
            break
