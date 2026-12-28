"""Run v3 on released evidence only. Use cached traces when already available."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from discuss import call,load
from research_factory.scientific_goal import goal_context

def interpret(root):
    score=load(root/'summary.json')
    plan=load(root/'frozen.json')
    assert plan['goal']==goal_context(root)['scientific_goal']
    design=load(next(root.rglob('design.json')))['design']
    evidence=[]
    for i in range(1,6):
        lock=load(root/'batches'/f'{i}-locked.json')
        observation=load(root/'batches'/f'{i}-observed.json')
        observation['offset']=lock['offset']
        observation['policy']=lock['policy']
        evidence.append(dict(id=f'Q{i}',kind='measurement',details=observation))
    evidence.append(dict(id='TEST',kind='comparison',details=score))
    evidence.append(dict(id='AUDIT',kind='diagnostic',details={
        'sampling':'Verified pool membership on all arms, IDs and budgets on each, no grader IDs, same archived DFT eV/atom labels and observed formula match. Random 101 through 110 match numpy.default_rng(seed).choice(4431,50,replace=False) without replacement. Same eligible pool with independent seed streams. They can share IDs and all use one fixed outcome archive. Descriptive SD. Earlier policy and fixed RF orders verified. Normalized stoichiometry by elemental fractions.',
        'execution':'Selections recomputed from saved scores. Starting rf, ridge, boost shared. 90 archived descriptors. Only prior and acquired data feed refits. Chooser uses no unreleased results. Archive known to curator, not to the design roles. One deterministic acquisition path. Synthetic credits for archived results only. No live DFT or stability modeling.',
        'adaptation':'For the initial mean overlap, compare set of 50 queries with first 50 by unrevised original arithmetic mean. This diagnostic is added after design. A scalar offset cannot affect the mean ranking. The fixed-forest comparison changes both estimator combination and refitting. Keep attribution narrow.'}))
    snapshot=dict(schema_version=1,source='replay',
        question=load(root/'question.json')['question']+' Judge whether this design achieved the stated screening goal and what the evidence shows about changing priorities and using corrections.',
        remaining_measurements=0,actions=[],evidence=evidence,context={**goal_context(root),'approved':design,
         'budget':'Five batches complete. Assess the actual observed hit counts, release checkpoint changes, recalibration and false-positive trigger, separate reference tactics, shortlist and limitations. Compact answer, up to five findings citing supplied IDs. Quantify the most informative failure or ambiguity. No code execution or extra measurements requested. No causal generalizations from a single run.'})
    analysis=review=None
    for turn in range(1,5):
        analysis=call(root,f'discovery-{turn}-analysis','results_analyst',dict(snapshot=snapshot,previous_analysis=analysis,previous_review=review))
        review=call(root,f'discovery-{turn}-review','results_analysis_reviewer',dict(snapshot=snapshot,analysis=analysis))
        print(turn,review['verdict'],flush=True)
        if review['verdict']=='accept':
            decision=call(root,'discovery-decision','next_step_proposer',dict(snapshot=snapshot,analysis=analysis,analysis_review=review,revision=None,open_proposals=False))
            print(decision['decision']['action'],flush=True)
            break

if __name__=='__main__':
    interpret(Path(__file__).resolve().parent)
