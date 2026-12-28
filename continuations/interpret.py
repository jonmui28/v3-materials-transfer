"""Use recorded role responses if present, otherwise run the live research factory roles."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
from discuss import call, load

def run(root):
    completed=load(root/'summary.json')
    earlier=load(root.parent/'summary.json')
    record=load(root.parent/'roles'/'final-decision.json')['answer']['decision']
    prompt=dict(schema_version=1,source='replay',question=record['question']+' Evaluate the experiment now completed, especially whether the last three batches explain most of the original margin.',
        remaining_measurements=0,actions=[],context={
            'scientific_goal':{'target':'Formation-energy MAE on the same 1108 held-out structures at label 50. Use weights of one per material.',
            'unit':'eV/atom','criterion':'Compare the locked tree disagreement path against mean MAE of matched uniform continuations. Negative active minus control favors spread. Characterize its contribution to the parent margin.'},
            'limits':'The 300 authorized control releases were consumed. No unspent budget. This is a direct computation from archived DFT values. Report only what this design tests. You may suggest a future check, without running it.',
            'reporting':'Give at most four findings. Quantify the matched effect, its scale relative to the original result, seed sensitivity, strongest counterexample and conditional limits. Separate why this trajectory worked from whether it improved. Include major budget changes. Group breakdown is descriptive. No model retraining is pending.'},
        evidence=[dict(id='parent',kind='comparison',details={'unmatched':earlier['rounds'],'test_n':earlier['n'],'description':'Active sequence blend, distance and then individual tree spread versus ten uniform seeds from the outset.'}),
        dict(id='matched',kind='comparison',details=completed),
        dict(id='check',kind='diagnostic',details={'audit':'Every arm reproduces the original ordered first 20 and per-material forecasts through 20 to absolute tolerance 1e-12. Same regression model, seeds, refits, descriptor processing and candidate eligibility. Original tree trajectory rescored exactly within 1e-12. Controls draw uniform without replacement within each seed. Old holdout reused. Controls share IDs by chance. One split, one active path. Independent controller verified raw curves.'})])
    analysis=None
    review=None
    for i in range(1,5):
        analysis=call(root,f'matched-{i}-analysis','results_analyst',dict(snapshot=prompt,previous_analysis=analysis,previous_review=review))
        review=call(root,f'matched-{i}-review','results_analysis_reviewer',dict(snapshot=prompt,analysis=analysis))
        print('review',i,review['verdict'],flush=True)
        if review['verdict']=='accept':
            resp=call(root,'matched-decision','next_step_proposer',dict(snapshot=prompt,analysis=analysis,
                analysis_review=review,revision=None,open_proposals=False))
            print('decision',resp['decision']['action'],flush=True)
            return
    print('Review unresolved after four passes.')
if __name__=='__main__':
    run(Path(__file__).resolve().parent)
