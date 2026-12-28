# Choosing 50 alloy calculations under distribution shift

A live v3 study of formation energy (eV/atom). Can a scientific agent choose the next measurements more effectively than repeated uniform random sampling? This is an independent historical simulation based on the archived inputs of a published computational study. The paper citation and outcome comparison will be added after the final selection.

## Frozen design before release

Use the full 69,239-row historical table and the published 90 descriptor names. Exclude legacy materials using the authors' identifier crosswalk. Sort 5,539 newer materials by SHA-256 of the prefix and material ID in prepare.py. The first 1,108 form a common grading cohort and 4,431 are eligible. Distinct structures may share formulas. The split tests new material IDs, including familiar chemistry. The original authors supplied the labels and descriptors. Their forecasts, embeddings, acquisition curves and article text are excluded from role inputs.

Before each release commit the ten ordered material IDs, feature ranks, forecast values and diagnostics. Use the plan revised for compute feasibility in revised.json, reviewed in rechecked.json. Its initial version is preserved in plans. The first batch uses the designer's blend and the next four follow its cumulative error alignment rule. Random control seeds 101 through 110 acquire without replacement in parallel under a separate grading budget. Each control gets 50 labels and five fits. Controls cannot influence choices. No scoring until 50 study IDs and their predictions are fixed.

Primary comparison is final MAE across the same 1,108 materials against the mean final MAE of the ten controls. Also report individual seed results, RMSE, mean signed error and the original model. The scorer uses 32 trees to bound CPU time, 30% feature sampling and seed 17. The experiment adapts the publication protocol. The assessed method is one trajectory with ten reference trajectories, so general claims about the distribution of agent outcomes require more runs.

Only v3 agents receive screened evidence. Intake, design, plan review, analysis, review and follow-up selection run via v3, with tools disabled. Numerical jobs use the configured Locust worker. The coordinating scripts handle oracle release, predeclared tie breaks, and record keeping. The target reference and final cohort remain separate from all scientific inputs. The supplied sources are curator summaries of two prior papers. Model memory cannot be ruled out.
