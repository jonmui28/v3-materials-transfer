# What does v3 pick when the question changes?

**The lowest-energy design found more qualifying structures than the dedicated screening design.** V3 changed which alloys it chose, and its three selection lists showed two clear winners across the three declared endpoints. Separate controls show where refitting helped and where an evidence-triggered switch made a difference.

| Scientific goal given before intake | Hits in 50 ↑ | Lowest queried energy ↓ | Holdout MAE ↓ |
|---|---:|---:|---:|
| [Find many qualifying structures](screen/research-factory.toml) | 44 | -0.94320 | 0.36262 |
| [Find the lowest energy](minimum/research-factory.toml) | 48 | -0.95307 | 0.35747 |
| [Predict across the holdout](accuracy/research-factory.toml) | 0 | 0.09494 | 0.12988 |

Energy and mean absolute error are in eV/atom. A hit is an acquired structure with formation energy at or below −0.500 relative to elemental references. For the other two tasks this count was only a retrospective comparison. The minimum objective asks for the single lowest observation. Holdout MAE scores an identical forest refit using each final set. No screening threshold was used as the scientific answer to either continuous task. There are 188 structures meeting the screening cutoff in the selectable archive.

**The accuracy path and either discovery path had zero selected IDs in common.** The two discovery lists shared 34 out of 50. The minimum-energy design selected the pool minimum in the opening batch, fifth in the recorded order. The formation energies describe archived calculations on previously known structures. Predicting relative to the elements cannot determine the competition among phases or experimental viability.

[Locked study plan](protocol.json) · [Pre-outcome commit](https://github.com/jonmui28/v3-materials-transfer/commit/d34deffa3b19b790d6c977ec1f9e9e1020ffe0e1) · [Study summary](summary.json) · [Full ordered lists](trajectories.json) · [Batch decisions](reaction_log.json) · [Analyst](roles/goal-1-analysis.json) · [Accepted review](roles/goal-1-review.json) · [Planner decision](roles/goal-action.json)

## What happened when predictions were wrong?

The numerical coordinator supplied a shared [menu](policy.py) of nine deterministic ranking rules and seven diagnostics. Each problem file specified its population, budget, direction and scientific criterion. Separate v3 sessions handled intake, selection design and review. The accuracy reviewer required an updating control that would keep the initial method. We used that test across **all** three goals. The plans, ordered shadow lists, full candidate set, reviewer records, trigger thresholds, control seeds and code digest were fixed before the first release of this replay. A machine-enforced role contract bound the primary metric and budget. The agents chose the starting methods and the evidence that would justify a different next choice. The v3 controller evaluated that rule using the previous batch, and the study adapter executed the unlocked method. There was no new free-form decision at release time.

| Goal | Acquisition actions across five batches | Evidence from the preceding ten releases |
|---|---|---|
| Screening | Arithmetic mean of three energy forecasts throughout | 10, 10, 8, 7 hits. Switching to the lowest forest estimates required a zero-hit batch. Batch five had nine hits. |
| Lowest single energy | Forest, forest, consensus, forest, forest | The average measured minus predicted energy rose to +0.219 eV/atom in batch two, exceeding +0.10. For batch three, v3 minimized the least favorable of three predictions. Bias then fell to −0.022. |
| Holdout accuracy | Tree spread, then four batches combining distance and tree spread | In batches one through four, 8, 9, 10 and 6 of the ten forest errors exceeded 0.25 eV/atom in absolute magnitude. Each count cleared the one-error trigger. |

The methods respond to observed deviations, but errors in targeted batches are not a population sample. The accuracy test fired at every opportunity. The size of its effect relative to another spread-only run answers a policy comparison. This test cannot show that it was necessary to wait for the evidence, since the same order could have been chosen by scheduling a switch after ten observations.

## Comparing adaptation with simpler methods

The **frozen** order uses the initial forecast table for the entire ranking and never updates the list. The **refit-only** control retrains on the outcomes of its own preceding queries at the same cadence while keeping the first acquisition method. The **reviewed** trajectory refits and follows its declared evidence test. All use 50 distinct IDs, five batches and the same scorer. All lists share their first ten ID choices within goal.

| Goal and endpoint | Frozen | Refit only | Reviewed strategy | Random mean |
|---|---:|---:|---:|---:|
| Find many qualifying structures | 44 | 44 | 44 | 1.800000 |
| Find the lowest energy | -0.953069 | -0.953069 | -0.953069 | -0.669853 |
| Predict across the holdout | 0.136442 | 0.142080 | 0.129885 | 0.253130 |

- **Screening.** The adaptive arm made exactly the same choices as refitting without a switch. It changed four IDs compared with its initial mean ranking and found the same 44 hits. The minimum run found 48 and the refit-only minimum run found 49. The researcher would have obtained more hits with the simpler refitted forest. A candidate-scoring method that directly estimates the probability of meeting the cutoff would be worth comparing on a new study.
- **Minimum.** All three variants reached the same global minimum of -0.953069 in the first batch. Switching changed seven of the last fifty IDs and had zero benefit on the declared goal. Refitting produced a substantially higher hit count than freezing, which is a different endpoint. In this fixed replay the best-observed metric had no improvement left after the first round.
- **Accuracy.** The full plan reduced final MAE by 8.58% versus spread with refitting alone and 4.81% versus the initial spread ranking. It shared 14 IDs with refitting alone and 13 with freezing. This is the only primary score that improved when switching was enabled. The earlier prediction-error policy scored 0.14021 on this cohort under a different protocol. We did not run a paired old-framework comparison.

### All nine arm scores

| Ordered selection | Hits | Best energy | Final MAE | Lowest-energy ID |
|---|---:|---:|---:|---|
| screen | 44 | -0.943198 | 0.362623 | mp-1078242 |
| screen-frozen | 44 | -0.943198 | 0.365145 | mp-1078242 |
| screen-refit | 44 | -0.943198 | 0.362623 | mp-1078242 |
| minimum | 48 | -0.953069 | 0.357474 | mp-1186951 |
| minimum-frozen | 40 | -0.953069 | 0.299962 | mp-1186951 |
| minimum-refit | 49 | -0.953069 | 0.355631 | mp-1186951 |
| accuracy | 0 | 0.094940 | 0.129885 | mp-1094232 |
| accuracy-frozen | 0 | -0.238669 | 0.136442 | mp-1228777 |
| accuracy-refit | 0 | 0.094940 | 0.142080 | mp-1094232 |

### Random controls

ID order in [orders.json](orders.json) comes from independent NumPy default_rng seeds, taking the first 50 from the full permutation without replacement. The numerical scorer cross-graded every control on both acquisition outcomes. It also refit a common forest for the accuracy controls. The control distribution describes draws conditional on the pool. It does not model uncertainty in one language model's policy or across different datasets.

| Prespecified family | Draws | Mean | Sample SD | Range | Strict wins by its corresponding design | Ties |
|---|---:|---:|---:|---:|---:|---:|
| screen | 10 | 1.80000 | 1.31656 | 0.00000 to 4.00000 | 10 | 0 |
| minimum | 1000 | -0.66985 | 0.13960 | -0.95307 to -0.28851 | 990 | 10 |
| accuracy | 100 | 0.25313 | 0.03301 | 0.18128 to 0.33832 | 100 | 0 |

For screening, the designer asked for one recorded draw. Seed 0 returned 3 hits. The table adds a matched ten-control family (101–110) from the same locked draw bank. These are random permutations, which differ from the earlier repository’s choice-based controls. The minimum design uses seeds 0–999 and the accuracy design uses 0–99. The groups share seeds. [Stored results](controls.json).

## Where to inspect each claim

| Task | Research request | Reviewed design and revisions | Locked order | Selection and release packets |
|---|---|---|---|---|
| screen | [Problem](screen/question.json) | [Role history](screen/plans/_designs/design-aa0657cf6f5c40b1a9b2ecee9562b89c/design.json) | [Eligible IDs and first 50](screen/locked.json) | [Live](screen/evidence/) · [Refit only](screen-refit/evidence/) |
| minimum | [Problem](minimum/question.json) | [Role history](minimum/plans/_designs/design-0befc515c825411b8de5ba9ba7f9bcc3/design.json) | [Eligible IDs and first 50](minimum/locked.json) | [Live](minimum/evidence/) · [Refit only](minimum-refit/evidence/) |
| accuracy | [Problem](accuracy/question.json) | [Role history](accuracy/plans/_designs/design-93f40e295dd5432db74f15dc9f1564c2/design.json) | [Eligible IDs and first 50](accuracy/locked.json) | [Live](accuracy/evidence/) · [Refit only](accuracy-refit/evidence/) |

The evidence directory records each candidate's ID, estimated formation energy, forest prediction and score before the ten outcomes are released. Controls have isolated histories. Refit-only packets carry the diagnostic as a shadow and deliberately override the selected method. A same-batch trigger in those records is evidence that a change would have occurred. The executed method field takes precedence.

## Reproduction and limitations

1. Checkout the parent study including this directory and install the [v3 framework revision](https://github.com/jonmui28/Agentic-Research-Factory-v3/commit/fecfed288f17c1de971ef620ec58b005bdfc2091) in a compatible Python environment. From this directory run `python audit_study.py` to verify goal definitions, frozen hashes, release order, decisions, numerical endpoints, and all seeded orders. `python evaluate.py` independently recomputes hits and minima from [archived candidate outcomes](oracle.json) and MAE from the per-structure [forecast matrix](predictions.csv). The forecast table includes the reference and 109 forecast vectors for each of 1,108 distinct IDs. The scoring holdout is separate from 4,431 eligible inputs. Code uses runtime assertions, so run without Python optimization. Run `python assess_goals.py` only for role inspection using v3 with the recorded role files. It can invoke live roles if answers are missing.
2. The parent [data preparation](../README.md#independent-checks) builds two NPZ files in a separate working folder. In that private directory, use `python ../study/three-goals/retrain.py` and `python ../study/three-goals/regrade.py` to retrain and compare the rankings and predictions. Assumes the full checkout is in ../study. Replay with the recorded numerical stack. For refit jobs the first historical forecast can be recreated locally or using the optional private v3 cluster profile. None of these offline checks needs to repeat the intake, designer or reviewer calls. Local computational replay is expensive. The run used v3's Locust workers and the declared historical precision and seeds. The first forecast was reused. See [receipts](receipts.json) for 24 learning jobs and 17 grading jobs. The study coordinator verified the raw forecast hashes, reranked all candidates from the forecast arrays and cross-checked the selected IDs. The replay utility checks rankings and prediction values rather than compressed binary timestamps.
3. Each update worker receives only the initial 69,239 archived rows with material properties, descriptors for the pool, distances, and preceding measurements from its own trajectory. Selection uses the recorded [acquisition signals](policy.py). The evaluator alone receives the scoring archive. Choices were written to local files before each release and preserved for audit. The design and initial baselines were committed publicly before the replay. File hashes are consistency checks, not independent timestamps for individual releases. Published release tables contain labels, so do not hand a fresh designer the complete repository. Use [the locked registration](https://github.com/jonmui28/v3-materials-transfer/commit/d34deffa3b19b790d6c977ec1f9e9e1020ffe0e1) for the pre-release state.
4. Intake, designer and reviewer ran independently for each written objective. The same menu and error diagnostics, including the screening threshold, were visible in all arms. Measurement metrics were defined by the researcher. V3 chose among available policies, specified scientific tradeoffs and locked conditional changes. The operator set the descriptor set, methods, split, budget, available diagnostics, scorer, statistical controls and eligibility. The assessor and its reviewer saw outcomes only for final interpretation. All live agents ran without web retrieval. Earlier benchmark results and the archive were available to the coordinating researcher. This is a test of decision behavior in a familiar problem, with no guarantee of blindness to model memory.
5. Interpretation is limited to one retrospective cohort and one trajectory per design. The records are stored DFT outcomes with archived descriptors for known structures. Distinct IDs can share chemistry. Formation energy is relative to elemental constituents. Decomposition, kinetic access, synthesis and laboratory performance require separate evidence. The earlier matrix and the new one use the same holdout. There was no independent test of plan quality across model seeds. Agent designs are research recommendations. Execution was a numerical archive replay authorized by the researcher, with no new physical experiments.

We adapted the original descriptors and DFT database for the candidate archive and the new cross-score matrix. See [Li et al. and the CC BY 4.0 data credit](../README.md#paper-comparison-and-data-provenance). Model settings and software are listed in [runtime.json](runtime.json).
