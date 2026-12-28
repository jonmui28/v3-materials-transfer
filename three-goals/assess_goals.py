"""Recorded evidence-only assessment using the v3 numerical results roles."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from discuss import call,load

def assess(root):
    summary=load(root/'summary.json')
    question='Did each goal cause v3 to prioritize structures that actually helped that specific objective? Was changing methods worthwhile when the evidence contradicted assumptions?'
    items=[dict(id='M',kind='comparison',details=summary),dict(id='P',kind='initial',
       details={'contract':load(root/'protocol.json'),'screening':'Use the count of distinct structures with archived DFT formation energy <= -0.5 eV/atom among 50. Higher is better. This is relative to elemental phases.',
       'minimum':'Minimize the single lowest acquired formation energy. No screening rule applies.',
       'accuracy':'Minimize final unweighted mean absolute prediction error on the common grading cohort in eV/atom. One fixed forest estimator across all lists, refitted including the fifty chosen labels.',
       'precautions':'This is an archival simulation. One 4431-structure pool, one trajectory per adaptive design. Same 69239 initial examples and same menu. No future results visible in design, all models refit using the released history. Diagnostic IDs are structures and can share a formula. The 1108-member holdout and predictions from a previous project were known to the operator. Agent design packets excluded earlier outcomes. Comparator budgets are retrospective simulations. Uniform control seeds overlap across endpoints.'})]
    for tag in ['screen','minimum','accuracy']:
        plan=load(root/tag/'locked.json')
        items.append(dict(id=tag,kind='diagnostic',details=dict(goal=plan['goal'],policy=plan['design']['selection_plan'],
              history=load(root/'changes.json')[tag],ablation=load(root/'changes.json')[tag+'-refit'],
              initial_metrics=summary['results'][tag+'-frozen'],retrained_metrics=summary['results'][tag+'-refit'])))
    items.append(dict(id='C',kind='diagnostic',details=load(root/'verification.json')))
    packet=dict(schema_version=1,source='replay',question=question,remaining_measurements=0,actions=[],evidence=items,context={
         'instructions':'Report four concise findings with IDs. Audit arithmetic. Compare the arms on all endpoints. State winners or ties, refits versus switches, which observation would overturn the interpretation, and any unexpected failure. Refit means the same initial method remains in force after every refit. Frozen uses the first ranking and refits the common forest only for endpoint scoring. Compare methods within a single experiment, avoid unsupported attribution. Use supplied evidence only, separate any suggested follow-up. At most 500 words. Budget closed. All MAE and minima are eV/atom.'})
    analysis=review=None
    for turn in range(1,5):
        analysis=call(root,f'goal-{turn}-analysis','results_analyst',dict(snapshot=packet,previous_analysis=analysis,previous_review=review))
        review=call(root,f'goal-{turn}-review','results_analysis_reviewer',dict(snapshot=packet,analysis=analysis))
        print(turn,review['verdict'],flush=True)
        if review['verdict']=='accept':
            result=call(root,'goal-action','next_step_proposer',dict(snapshot=packet,analysis=analysis,analysis_review=review,revision=None,open_proposals=False))
            print(result['decision']['action'],flush=True)
            break

if __name__=='__main__':
    assess(Path(__file__).resolve().parent)
