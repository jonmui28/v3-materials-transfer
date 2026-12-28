# Which 50 alloys should we calculate next?

**Goal transfer.** Three live v3 designs selected from identical inputs under three research objectives. Two led on their own metric. Only the accuracy arm benefited on its own metric from switching rules. [Read the matched comparison and failed screening test](three-goals/README.md).

**Discovery objective.** Given a 50-structure budget, v3 selected 44 structures with formation energy at or below −0.500 eV/atom. Its earlier error-reduction policy selected zero. [Read the low-energy screening study and shortlist](low-energy/README.md).

**Follow-up with the first 20 labels held fixed.** The final 30 tree-spread selections lowered MAE by an additional 12.3% versus ten uniform continuations. Most of the original lead preceded this switch. [Continuation results, limitations and per-material forecasts](continuations/README.md)

**The v3 policy beat all ten equal-budget random controls on the held-out set.** Mean absolute error in formation energy fell from 0.36583 to 0.14021 eV/atom. The average random control ended at 0.25498 eV/atom. With 20 acquired labels, v3 already had lower error than the best of the ten controls at 50.

| Labels acquired | Acquisition policy for latest ten | Policy MAE | Random mean MAE |
| ---: | :--- | ---: | ---: |
| 0 | Historical model | 0.36583 | 0.36583 |
| 10 | Blend | 0.20989 | 0.33584 |
| 20 | Distance to historical structures | 0.17121 | 0.29900 |
| 30 | Tree disagreement | 0.16047 | 0.27921 |
| 40 | Tree disagreement | 0.14424 | 0.27130 |
| 50 | Tree disagreement | 0.14021 | 0.25498 |

The fixed grading cohort contains 1,108 newer Materials Project structures. All energies are archived DFT calculations. We simulated acquiring them by unlocking ten values at a time. The model saw 50 unique structure IDs with 49 different formulas. The controls used a separate experimental budget. All selection and control runs used the same historical training set, model settings and grading cohort.

At 50 labels, the policy minus control MAE averaged **−0.11477 eV/atom**. The ten control results ranged from 0.21078 to 0.30937. The sample SD of paired differences was 0.03449 and its standard error was 0.01091 eV/atom, conditional on one policy trajectory and one split. The final policy RMSE was 0.22519 eV/atom and its average prediction minus reference was −0.05094 eV/atom. [Individual controls and curves](summary.json) · [Per-structure predictions](scores/grading.csv)

## What changed scientifically

V3 began by combining chemical diversity, distance to historical examples and the dispersion of tree predictions. All ten first-round energy forecasts were too low. The mean underprediction was 2.14689 eV/atom among these intentionally selected samples. The designer had specified a rule for updating which signal to trust. It rewarded signals that ranked large fresh absolute errors highly within each batch. After ten labels, historical distance led the six alternatives. After twenty labels, tree disagreement led and kept the lead. The four follow-up proposals matched the rule: distance once and tree spread three times. These role calls interpreted successive evidence prefixes in replay. The controller executed the frozen rule.

These diagnostic scores rely on selectively observed residuals. They can miss regions where every tree agrees on an incorrect forecast. The explicit test of large distance combined with low spread had just one qualifying acquisition across all five batches. It gave little opportunity to detect that failure. The mean chemical distance between pool members and the closest batch member was **larger** for the first batch than for a single random reference (0.6654 vs 0.5807). Ten different formulas still left substantial gaps in chemical coverage. [Batch evidence](history/) · [Critical review of the analysis](roles/after-3-2-review.json)

### Where the gain came from

The following post-run diagnostics split materials by their true formation energy. The picker could not use this information. Units are eV/atom throughout.

| Withheld formation energy | Structures | Original MAE | V3 at 50 | Random at 50 |
| --- | ---: | ---: | ---: | ---: |
| ≤ 0 | 486 | 0.0597 | 0.0614 | 0.0582 |
| > 0 to 0.5 inclusive | 446 | 0.1267 | 0.1376 | 0.1089 |
| > 0.5 | 176 | 1.8172 | 0.3647 | 1.1686 |

The 176 highest-energy structures account for more than the entire net improvement over random selection. Across the other 932 structures the two subgroup errors both got worse. For screening candidates near a reference energy, it would be important to define success around that use before the run. Formation energy relative to the elements alone does not establish stability against competing compounds.

The [matched follow-up](continuations/README.md) now compares tree spread against uniform continuation after these same 20 labels. Continuing with historical distance remains an untested alternative in that design. The advantage over the random mean was already 0.12779 eV/atom when tree spread took over. At 50 it was 0.11477. The present result tests the whole procedure. It cannot assign the gain to the switches, model choice or language-model reasoning in isolation.

## Paper comparison and data provenance

Kangming Li et al., [A critical examination of robustness and generalizability of machine learning prediction of materials properties](https://doi.org/10.1038/s41524-023-01012-9), npj Computational Materials 9, 55 (2023), Figure 10. Their targeted sampling in an isolated UMAP region reached about 0.13 against about 0.27 eV/atom for random sampling with 50 labels. Disagreement among different models also performed well. V3 independently obtained the same direction of change. V3 emphasized disagreement among individual trees within a forest after the first two batches, which differs from a committee of different algorithms. The common test cohort, sequential acquisition, model size and random seeds differ. Numerical comparison across protocols cannot establish superiority.

Data and predefined descriptors adapted from [Li, DeCost, Choudhary, Greenwood and Hattrick-Simpers, Zenodo](https://zenodo.org/records/7659267), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). We used the archived tables, alias mapping and the same input column names for each model. No table of paper predictions, author acquisition rankings or resulting labels from their active learning entered the prompt. The code reads the published column list as a literal. This gives the factory a prepared representation. No claims about learning features from raw crystals are tested here.

The agents received a screened pair of earlier source summaries, with web search disabled. Inputs and outputs are in this archive. The coordinating process knew the target and staged the benchmark. The agents saw a six-policy menu. They could propose weighting, rank construction and the switch rule. The full article, later literature, protected grading scores and future labels were excluded from agent packets. This controls direct access while leaving possible model memory and methodological hints from the menu.

### Design and run history

The initial designer requested an extensive historical replay. The coordinator imposed a compute limit and the designer and reviewer revised the plan before label release. See [first design](plans/_designs/design-84d4432ed2cf4bc0b0249b16d6731ff9/design.json), [approved amendment](revised.json), [review](rechecked.json) and [problem file](research-factory.toml). The coordinator translated the policy to deterministic code. The Git log separates locked choices from the subsequent DFT releases. The first set of random-control jobs failed at module import. The standalone grader now includes the model module through runpy. The original seeds and comparator definition were retained. The evaluator verified the 16 successful cluster job output digests and checked all 50 selections from their stored ranking signals.

Live v3 role analyses in [roles](roles/) used replay packets for each successive prefix of released evidence. Their recommendations are retrospective checks. The frozen numerical rule chose the actual batches. Control jobs ran separately and the scientific agents received only the final score summary after all budgets were locked. The reviewer requested added chemical coverage and agreement checks. The analyst revised its final interpretation twice. The reviewer [accepted attempt three](roles/final-3-review.json). In its [final decision](roles/final-decision.json) the proposer asked for a new comparison with ten random continuations from the identical 20-label training state. The 300 extra simulated queries were subsequently authorized and recorded separately in [the continuation study](continuations/README.md). The coordinator also allowed up to two additional repair attempts for batch 3 and the final analysis, using their original snapshots. These interpretation revisions never changed a measurement or the test metric.

### Limitations and checks

The 2,261 historical alloys also present in the later snapshot had an absolute energy difference averaging 0.00693 eV/atom (median 0.00436). Eight differed by more than 0.1 eV/atom and the largest change was 0.29034. This checks for gross incompatibility but cannot establish unchanged corrections for the new materials. Structural descriptors from the database can reflect relaxed geometries. We estimate savings in label queries for an existing descriptor table. The study does not measure the full cost of computing descriptors or predicting new unrelaxed structures. The split is by material ID and permits compositional overlap and polymorphs.

## Frozen design before release

Use the full 69,239-row historical table and the published 90 descriptor names. Exclude legacy materials using the authors' identifier crosswalk. Sort 5,539 newer materials by SHA-256 of the prefix and material ID in prepare.py. The first 1,108 form a common grading cohort and 4,431 are eligible. Distinct structures may share formulas. The split tests new material IDs, including familiar chemistry. The original authors supplied the labels and descriptors. Their forecasts, embeddings, acquisition curves and article text are excluded from role inputs.

Before each release commit the ten ordered material IDs, feature ranks, forecast values and diagnostics. Use the plan revised for compute feasibility in revised.json, reviewed in rechecked.json. Its initial version is preserved in plans. The first batch uses the designer's blend and the next four follow its cumulative error alignment rule. Random control seeds 101 through 110 acquire without replacement in parallel under a separate grading budget. Each control gets 50 labels and five fits. Controls cannot influence choices. No scoring until 50 study IDs and their predictions are fixed.

Primary comparison is final MAE across the same 1,108 materials against the mean final MAE of the ten controls. Also report individual seed results, RMSE, mean signed error and the original model. The scorer uses 32 trees to bound CPU time, 30% feature sampling and seed 17. The experiment adapts the publication protocol. The assessed method is one trajectory with ten reference trajectories, so general claims about the distribution of agent outcomes require more runs.

Only v3 agents receive screened evidence. Intake, design, plan review, analysis, review and follow-up selection run via v3, with tools disabled. Numerical jobs use the configured Locust worker. The coordinating scripts handle oracle release, predeclared tie breaks, and record keeping. The target reference and final cohort remain separate from all scientific inputs. The supplied sources are curator summaries of two prior papers. Model memory cannot be ruled out.

## Independent checks

This experiment used [v3 at 5983471](https://github.com/jonmui28/Agentic-Research-Factory-v3/commit/598347147638c3d5b2a2b57c98417d651abf7ee6). The problem and proposal rule are in this independent repository. A candidate ID denotes a crystal structure, so two structures with the same composition can both be measured. The calibration terms in [the draft](revised.json) describe unmeasured predictions. They do not give experiment approval. The replay uses only archived values and never starts an electronic structure calculation.

The MAE difference is the unweighted average absolute error over the 1,108 held-out structures for the study minus the analogous mean over ten controls. Post-grading analysis by energy uses the true outcomes for interpretation only. Recompute the intermediate positive group by subtracting the above-half subtotal from the positive subtotal before dividing by 446. The coding harness computed a batch distance reference from one independent uniform subset per round. That reference is separate from the ten scoring controls.



For a quick audit clone the repository and run `python score.py` with NumPy installed. This reads the public grading CSV and verifies every recorded MAE, RMSE and signed error at every budget before printing the comparison. Predictions use eV/atom. A score of zero means perfect agreement with the archived reference.

For full verification, use Python 3.11 with NumPy, SciPy, pandas and scikit-learn. See [run environment](runtime.json) for recorded versions and the archive checksum. Use a new private working directory with a checkout at ../study. Download the original data.zip and the active learning Python file from the Zenodo link. The parser reads its column list without executing external code.

```bash
python ../study/prepare.py data.zip ORIGINAL_SCRIPT
python ../study/audit.py
python ../study/replay.py
```

Replace ORIGINAL_SCRIPT with the downloaded acquisition file. The audit checks both cohort digests, labels, commits to pool and test membership, frozen pick IDs, repeated draws and scoring. The CPU replay additionally retrains the predictors, verifies the acquired sequence and repeats the graded fits. It needs substantially more compute. Use the same numerical environment for bitwise replication. All three scripts run offline.

The [cluster runner](cluster.py) is a portable equivalent of the coordinating commands for a configured v3 installation. It needs separate private storage for the archive, jobs and profile. One can run it instead of the local replay in a fresh prepared directory. The coordinator used the v3 Locust Python interface on actual CPU workers. Numerical outputs are checked against the [receipt hashes](jobs.json). Publication excludes cluster profiles, credentials, absolute paths and unreleased acquisition labels. The final ground truth appears in the grading CSV solely for verification. Do not feed the graded checkout to a fresh blinded agent.

`discuss.py` defines the analysis functions. The stored role packets include inputs, answers and execution metadata. They permit offline review of the recorded reasoning. Calling discuss with a fresh output tree invokes paid model roles. Numerical replay and independent scoring use no model calls.
