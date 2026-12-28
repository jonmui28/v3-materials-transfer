# Matched continuation study

[Requested experiment](../roles/final-decision.json) · [Frozen starting state and draws](frozen.json)

Use the same 20 material IDs in the same order, the same forest, refits, preprocessing and held-out IDs. Retain the original tree-spread trajectory as the comparator. Give each random continuation thirty draws from the 4,411 remaining candidates, in three batches of ten. Budget is 300 archived DFT label releases across ten controls. The original grading cohort has already been scored in the parent study. These are fresh random continuations on that same cohort.

Lock the ordered IDs and hashes before fetching any new control outcomes. The primary outcome is the policy's final MAE minus the average of the ten new final MAEs, in eV/atom. A negative value favors tree spread. Conditional uncertainty describes only seed variation. This is a diagnostic comparison with uniform draws after batch two.
