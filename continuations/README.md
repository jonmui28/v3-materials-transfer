# Did the last thirty selections earn their cost?

**Tree disagreement finished with 12.3% less mean absolute error than the average random continuation.** It beat all ten random continuations. All trajectories began with the identical first 20 measured structures. The mean absolute error (MAE) measures the typical magnitude of the difference between predicted and DFT formation energy, in eV/atom. Lower values are better.

The [original agent's question](../roles/final-decision.json) concerned how to spend the remaining budget after V3's initial blend and distance selections. We gave that exact ordered training set to each control, then drew the remaining samples uniformly. V3 prioritized large standard deviation across individual tree predictions, refitting after every ten labels. The comparison uses the original locked tree trajectory [from the parent experiment](../summary.json).

![The shared predictions at twenty labels separate after the two selection rules diverge](curves.png)

| Labels per trajectory | Tree disagreement | Mean of ten random continuations | Range of controls | Tree minus random mean |
|---:|---:|---:|---:|---:|
| 20 | 0.17121 | 0.17121 | 0.17121 to 0.17121 | +0.00000 |
| 30 | 0.16047 | 0.16740 | 0.15599 to 0.18226 | -0.00693 |
| 40 | 0.14424 | 0.16317 | 0.15413 to 0.16981 | -0.01892 |
| 50 | 0.14021 | 0.15985 | 0.14699 to 0.16601 | -0.01964 |

The last 30 labels lowered v3's MAE by **0.03100 eV/atom**. The same number of random draws improved MAE by **0.01136** on average. The extra gain was 0.01964 eV/atom. At 30 labels at least one random seed had a smaller error than the tree path. At both 40 and 50 labels it beat every control. Its lead over the control average grew by only 0.00071 in the last batch. These intermediate scores were descriptive. The locked primary outcome was the result at 50.

## How much of the earlier result survives?

In the earlier experiment, uniform sampling from the very start produced an average error of 0.25498, against 0.14021 for the v3 sequence. After giving uniform sampling v3’s first twenty selections, its final average error fell to 0.15985. The remaining advantage of 0.01964 was **17.1% of the original 0.11477 eV/atom gap**. Most of that advantage was already present at the switch. This ratio compares two observed margins. The two sets of random controls have different seeds and starting states. The experiment does not uniquely assign the rest of the gain to any mechanism or isolate the first two tactics from each other.

Every arm used one fixed set of 1,108 withheld structures, a common 4,431-member eligible pool and the same random forest with seed 17. V3 supplied one trajectory. The ten controls varied only the selection seed after label 20. Final paired differences have a sample SD of 0.00629 and a conditional standard error of 0.00199 eV/atom. These measure variation over random continuations with the study path and test cohort fixed. Replication across new policy runs, splits and different scientific tasks remains open.

## Which materials benefited?

These are exploratory subgroups based on actual formation energy per atom. True energy is available at scoring time. It cannot be used to select a material in advance. Each row reports MAE in eV/atom.

| Reference formation energy | Count | Shared at 20 | V3 at 50 | Random at 50 |
|:---|---:|---:|---:|---:|
| At or below 0 | 486 | 0.06035 | 0.06135 | 0.05773 |
| Above 0 through 0.5 | 446 | 0.13011 | 0.13757 | 0.11451 |
| Above 0.5 | 176 | 0.58147 | 0.36467 | 0.55671 |

Improved predictions for the 176 highest-energy structures drove the aggregate win. In the other two groups, the tree path finished with higher MAE than both the shared starting point and the average random continuation. The lower-positive group showed the largest reversal. If the decision is which low-energy materials merit further investigation, the accuracy metric should directly represent the screening goal. Thermodynamic stability requires checking decomposition against other phases.

## Individual seeds

The primary contrast is study MAE minus control MAE at 50 labels. Each negative value favors tree spread.

| Control seed | Control MAE | Paired difference |
|---:|---:|---:|
| [201](results/201.json) | 0.161066 | -0.020854 |
| [202](results/202.json) | 0.154564 | -0.014352 |
| [203](results/203.json) | 0.161043 | -0.020832 |
| [204](results/204.json) | 0.152754 | -0.012542 |
| [205](results/205.json) | 0.146992 | -0.006780 |
| [206](results/206.json) | 0.164989 | -0.024777 |
| [207](results/207.json) | 0.163842 | -0.023631 |
| [208](results/208.json) | 0.163081 | -0.022869 |
| [209](results/209.json) | 0.166006 | -0.025794 |
| [210](results/210.json) | 0.164147 | -0.023935 |

## Audit and agent history

[Budget request](../roles/final-decision.json) · [Frozen protocol](https://github.com/jonmui28/v3-materials-transfer/commit/ce4591f05f88956883ad8ae8c98c61e04001d599) · [Original results](https://github.com/jonmui28/v3-materials-transfer/commit/c1382e7af6c395372fdb00ef3458f36cced50ccb) · [Numerical summary](summary.json)

The numerical jobs used the original forest and evaluator code. Locust ran ten random controls with seeds 201–210 and one independent replay of the locked v3 run. The study design and IDs were committed before the new calculations. The evaluator passes complete offline archive data to grading workers. The acquisition orders are fixed first and the DFT labels serve only to fit each prefix and score it against the held-out references. No future label or test score enters selection. The held-out outcomes were available in the parent study before this diagnostic was requested.

There were 300 costed control releases covering 289 distinct additional structures. Each control drew 30 distinct eligible IDs. Some controls shared structures. None of their new draws coincided with v3's last 30. All IDs were regenerated using the original ordered candidate vector and independent NumPy random generators. Each receipt was checked against the SHA-256 hashes of both returned files. The archived table and the new table match by ordered material ID. All refits reproduced the same predictions at 0, 10 and 20 to absolute tolerance 1e−12. Seed 0 repeats the original study at every refit. All curves were rescored independently from 73,128 individual forecasts.

The live v3 [results analyst](roles/matched-1-analysis.json) used the aggregate records, the [analysis reviewer](roles/matched-1-review.json) accepted the interpretation, and the [next-step proposer](roles/matched-decision.json) stopped at the authorized budget. The agent exchange happened after scoring. It evaluated the locked acquisition trajectory.

## Reproduce the comparison

- Download this entire repository, preserving LF line endings. From its root run `python continuations/verify.py` with NumPy installed. It joins each forecast to its material ID, checks all control orders against [the frozen plan](frozen.json), checks that each run excludes the grading cohort, and recalculates errors throughout the trajectories. It also verifies that all predictions through the shared prefix and the entire study replay match the earlier [reference table](../scores/grading.csv) to 1e-12. Archived [per-material forecasts](predictions.csv) use seed 0 for the tree path. All other columns use controlSeed_budget.
- To verify the random number generator and run all model fits, prepare blind.npz and key.npz in a fresh private working folder using the [parent instructions](../README.md#independent-checks). From that folder run `python ../study/continuations/replay_matched.py` with the study checked out at ../study. The optional `--profile` argument selects the v3 cluster runner, which approves and submits eleven numerical jobs. The default runs locally. Use the [original environment](../runtime.json) and preserve file bytes. Raw inputs stay outside source control. Each trajectory gets an isolated directory, and audit assertions require ordinary Python execution without optimization.
- The [worker](continue_run.py) verifies the input digests, constructs the order using the archived ID vector, and calls the original [scorer](../grade.py) and [forest](../model.py) as shipped. The scoring workers refit the forest at 0, 10, 20, 30, 40 and 50. Repeating the historical and shared fits costs CPU time but uses no fresh outcomes. The first 20 IDs cannot reappear among the new 30. Different controls may draw the same ID by chance. [Job receipts](jobs.json) include the cluster job numbers and returned file digests. [Ordered IDs and scores](results/) are available for each control.
- Run `python continuations/plot.py` with Matplotlib to redraw the trajectories. Run `python continuations/interpret.py` in v3 to check the cached agent exchange. The original article and study identity stay outside the role prompts. The roles receive aggregate evidence. The trace files contain their packets, replies and review verdicts. A missing cache entry causes a live role invocation. The independent numeric audit is offline.
- The archive used for the calculations is attributed and linked in the [parent data section](../README.md#paper-comparison-and-data-provenance). The data are Materials Project calculated energies. A control release is a simulated label lookup, not a laboratory measurement or a new DFT calculation.
