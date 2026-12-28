# Finding low-formation-energy alloys with 50 lookups

**V3 found 44 qualifying structures out of 50 (88%), spanning 43 distinct reduced formulas.** The earlier prediction-error policy found zero with the same budget. A one-time forest ranking already found 40. Changing the goal changed every material selected in this replay. The evidence for a separate advantage from repeated refitting is much narrower.

[Ranked shortlist and all six misses](shortlist.md) · [Problem definition](research-factory.toml) · [Batch history](batches/) · [Analysis](roles/discovery-2-analysis.json) · [Accepted review](roles/discovery-2-review.json) · [Final decision](roles/discovery-decision.json)

## What the agents were asked

> We want to find promising low-energy alloy candidates. Which structures should we calculate to maximize the number of genuinely low formation energies we discover? How should our choices adapt if the measurements contradict us?

The coordinator set the outcome and scientific meaning before intake. The primary endpoint counts distinct Materials Project structure IDs with DFT formation energy at or below **−0.500 eV/atom**, relative to the elemental references used by the archive. Ties count. The cutoff deliberately rewards substantial negative formation energy. Different structures may have the same composition. The supplementary formula counts group identical fractional elemental compositions, irrespective of formula order or multiplicity.

The researcher wants promising low-energy candidates. Our [goal](research-factory.toml) defines a hit before intake as a structure with archived DFT formation energy per atom at or below −0.500 eV relative to elemental references. This user-inspired operating point tests discovery utility. It cannot establish thermodynamic stability against competing phases. Existing outcomes are replayed sequentially in five equal batches. No new DFT calculations or synthesis.

We provided the same descriptors and acquisition budget, the original three forecasting models, two older source summaries and a new [question](question.json). V3 received no previous scores, acquisition lists or archive labels from the eligible cohort during design. It supplied the algorithm implemented in [acquire.py](acquire.py). The coordinator translated the approved algorithm into Python before any release. Each ten-structure lock precedes its outcomes. The starting predictions are identical to the original run. The switch and frozen comparator IDs are specified in [the manifest](frozen.json). Prediction units are eV/atom. ID order breaks ties.

The input tables were already available to the parent grader. This is a controlled information replay. Evidence isolation applies to the v3 roles and to the acquisition function. The evaluator can inspect archive files. The study tests performance under one split and one threshold.

## Cumulative discoveries

| Total queries | V3 discovery | Initial forest, frozen | Earlier v3 policy | Random mean | Distinct hit formulas in V3 |
|---:|---:|---:|---:|---:|---:|
| 10 | 10 | 10 | 0 | 0.8 | 10 |
| 20 | 20 | 17 | 0 | 1.2 | 20 |
| 30 | 28 | 23 | 0 | 1.8 | 28 |
| 40 | 35 | 31 | 0 | 2.4 | 34 |
| 50 | 44 | 40 | 0 | 2.7 | 43 |

The control arms from the original experiment used NumPy seeds 101–110 with uniform draws without replacement within each run. Their hit counts in order were **1, 5, 2, 6, 3, 2, 0, 2, 4, 2**. They averaged 2.7 with sample SD 1.83 hits. V3 beat the ten-run mean by 41.3 hits and exceeded each individual control. Random arms can share IDs. These are descriptive differences on one pool with one replay of the live design. The [numeric report](summary.json) contains all 13 ordered arms at five budgets, formula counts and energies.

The strongest single discovery by this policy was **YAlPd2** ([mp-1078242](https://next-gen.materialsproject.org/materials/mp-1078242)) at -0.94320 eV/atom. The fixed forest’s lowest was **Sc2PdRh** ([mp-1186951](https://next-gen.materialsproject.org/materials/mp-1186951)) at -0.95307. The static policy would have won a contest for the single lowest energy. The researcher's primary endpoint was the **number** meeting the cutoff. Counting distinct formulas also favored the study over the fixed forest, 43 to 39. There were at least 50 qualifying IDs in the union of previously scored arms and this study, so a perfect hindsight outcome would have been 50.

### What changed as labels arrived?

The coordinator supplied three existing predictors and the objective. The [intake, experimental designer and reviewer](plans/_designs/design-29d0fe36255649b1860a7b7db4dd921a/design.json) chose and checked a quantitative decision rule. Before the first release we translated it into the short [selector](acquire.py) and locked the inputs and control orders in [the protocol commit](https://github.com/jonmui28/v3-materials-transfer/commit/172d96d91b4ed665d4dd2d7ab9aa627b50e28da0). The controller handled material IDs and the numerical fits. The agents interpreted results after all releases. No per-round language-model decision was inserted into the frozen rule.

A 32-tree random forest, ridge regression and histogram gradient boosting predicted energy for every remaining eligible structure. Round one sorted by their mean. Each refit used the same historical 69,239 records and the labels for already selected structures. V3 corrected each model by the cumulative median of measured minus previously predicted values. More than five false positives in a single batch would have triggered a switch to ranking by the least favorable corrected forecast in the next batch. A new batch with five or fewer would return the rule to the mean.

| Batch | Forecast hits | Verified hits | False positives | Selection rule | Same choices as current forest top ten |
|---:|---:|---:|---:|---|---:|
| 1 | 10 | 10 | 0 | mean | 7 |
| 2 | 10 | 10 | 0 | mean | 4 |
| 3 | 10 | 8 | 2 | mean | 0 |
| 4 | 10 | 7 | 3 | mean | 1 |
| 5 | 10 | 9 | 1 | mean | 3 |

All five batches used the mean. The last batch recovered from seven hits to nine after the fourth update. The trigger never fired. The median corrections move every mean by the same constant, so they affect the predicted cutoff crossing but preserve the order. Model refits can change the order.

As an exploratory check, we compared the actual acquisitions with the first 50 IDs in the [frozen arithmetic mean ranking](initial_mean.json) reconstructed from the untouched starting forecasts. Both contain 46 of the same IDs. Three of the four additions were hits. Among 47 static picks with an already released reference, 41 qualified. Three others have no outcome in the budgeted comparison records. The frozen mean would therefore score **41 to 44**, so refitting contributed **zero to three** extra hits against that particular comparator. No extra labels were released for this diagnostic. Comparing with the frozen forest changes both the combination of models and the refit behavior.

## How to read these results

The parent policy sought to reduce average error on unseen structures, and queried many compounds with large positive energies. Its 0/50 discovery score here reflects its different objective. This study supplied the research goal before problem intake. It shows that v3 can design a very different selection rule when the goal changes. The same three prediction models and descriptors were available in both runs, but the planning constraints, available decision rules and role calls also differed. This run cannot establish that the configuration field alone caused the change or that the method is globally optimal.

Formation energy relative to the elements is a screening signal. An alloy can meet the threshold and still decompose into lower-energy competing phases. To claim thermodynamic stability one would need phase competition, including energy above the convex hull under a consistent reference scheme. Kinetic access, synthesis feasibility and laboratory performance require further evidence. These are archived calculations on known structures using precomputed features. No laboratory experiment, new DFT calculation or new material discovery is claimed.

## Audit trail and reproduction

- [Scientific input](question.json) and [design review](plans/_designs/design-29d0fe36255649b1860a7b7db4dd921a/design.json). The two supplied literature digests are from the parent [screened sources](../sources.json). Web access was disabled in role traces. The role calls used historical mode. The material archive was already present in the coordinating environment. The new problem explicitly names the low-energy goal and the estimators. This is a retrospective goal-transfer study with role-level isolation.
- [Original split](../split.json), [input hashes](frozen.json), [compute record](jobs.json), [five locks and receipts](batches/) and [comparison labels](archive_releases.json). The first forecast grid was reused byte-for-byte from the original historical fit. The four later forest and auxiliary model updates ran through v3 on Locust. Each worker got a descriptor archive with historical labels, a fixed distance vector, and only the preceding IDs and measured energies. The selector has no archive key input. The coordinating process pushed each ordered selection before releasing the ten values. The label file is available to the grader. The separate 1,108-structure grading cohort was excluded from this screening pool of 4,431 candidates.
- All released energies and formula identities were checked against the original tabulated archive. We re-created the ten uniform draws by seed and the single-forest comparator by sorting the initial predictions with ascending ID ties. We replayed all five selection steps from the actual saved forecasts. The offline audit checks the batch arithmetic, predictions, budget, statuses, control histories, formula counts and final summary.
- From a checkout of the complete study, run `python low-energy/check.py` with NumPy and SciPy installed. Run `python low-energy/assess.py` to print the scores. To retrain from the archived input files, follow [the parent data recipe](../README.md#independent-checks) up to and including prepare.py, then use `python ../study/low-energy/reproduce.py` in the fresh private data directory. The optional `--profile` argument requests five Locust jobs through v3. The original run reused the first parent forecast. Use the same library versions as [the parent runtime](../runtime.json). The [interpretation program](interpret.py) reuses recorded agent packets when present. Missing records trigger live model calls. The first analyst revision timed out once. The identical packet was retried, and the [second review](roles/discovery-2-review.json) accepted the revision. The planner stopped with the budget spent.
- Data and descriptors are derived from [Li and colleagues' Materials Project archive](https://zenodo.org/records/7659267), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Candidate reference energies, formulas, ordered release records and derived comparisons are presented here with the modifications described above. The original paper evaluated robustness and acquisition for prediction error. The work here asks an additional discovery question.
