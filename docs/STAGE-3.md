# Stage 3 · BENCH-REFLECT

## Reproduction

Keep original Stage 1 and Stage 2 files separate. No migration is required. STAGE3.bat opens a paused local dashboard. Do not share the address, local state or database. Runs use trusted Python code with user-level OS privileges. The HTTP console is local only and displays evaluator information unavailable in the policy packet. The initial layout defaults to seed 17 with two units per source. Use a fresh path per configuration. To resume a non-default saved world pass its path alone.

```powershell
py -3 -m unittest discover -s tests -v
py -3 -m src.mykyta.stage3 --db runs/alpha.sqlite --seed 101 --capacity 2 --mode active --stream 5101 --cuts 200
py -3 -m src.mykyta.stage3 --db runs/alpha.sqlite --cuts 0
py -3 -m src.mykyta.panel_study
```

The CLI uses the separate driver subprocess. The faster study uses the same transition and proposal functions in memory. Database startup verifies the chain by replay. The fixed earlier Stage 2 contrast tool is for Stage 2 files only.

## What is learned

* At each accepted proposal the authority persists predicted conditional probabilities and an expanding base rate before any effect. Each binary estimate starts at 1/2 with one pseudo-count on each outcome. The next paid observation supplies evidence. A missing or non-consecutive observation is never scored as a negative outcome. Forecast errors use the Brier score. The dashboard reports separate scores for displacement, warning, collection, low readings and recovery.
* The supplied self-model tracks elapsed cycles and observed moves since service. It learns the frequency of low diagnostic readings in age and movement bins. It may defer a check for a single cut under low estimated risk. A positive low reading with at least 14 units initiates a comparison of immediate service versus one wait, followed by a paid diagnostic. Controls can then recover. The allocation bit is deterministic from the trial stream and completed count. The stream is separate from the simulator generator, paired by layout in this study. This is a scoped intervention on a supplied maintenance action. The driver does not discover the underlying components or infer a unique internal cause.
* The world model estimates collection success conditional on signal and whether the last cut attempted collection at a previously successful site. This includes past hits followed by a miss. It cannot see source capacity. The first four opportunities per signal and periodic probes explore repeat collection. With sufficient data, a probability of at least 0.60 can override cooldown. The agent revises estimates within a designed policy. The hypothesis classes, interventions, thresholds and update rules are designer choices.
* The original and masked controls log predictions but do not act on them. Masked routing ignores collection history and retains visit counts. Shadow pays for exploration and diagnostic comparisons while ignoring learned advice. Active can use both learned rules. Policy changes can alter subsequent observation opportunities. Reported errors describe each arm's own data. One modeled cycle unit includes the bounded bookkeeping, with actual CPU and persistence costs unpriced.

## Evidence boundaries

Implements selected ideas from MFSR-4/5/7/8/9, SM §§11–14B, IHE §§3–5 and QTC §§1–4. Preserve UO U11, with model output limited to proposals. The hidden world and admissible action checks stay external. Tests cover changing an estimate, sham substitution, indistinguishable views, forged fields, replay divergence, resumption during probes and equivalence to Stage 2 under the original mode. No full QT conformance, spontaneous individuation, subjective experience or permanent improvement is inferred.

## Results on the frozen panel

Closing stock (mean of 12 paired worlds), including depleted runs. All original four arms reproduced the same aggregate and individual stock results after restricting the driver to an allocation bit instead of the stream identifier. The initial stream identifier was derived from the seed and could have disclosed layout information. The policy used it only for assignment. The revised process receives a bit and never receives the identifier. This is a deterministic comparison, not a new independent replication.

| Policy | Capacity 2 | Capacity 1 |
|---|---:|---:|
| Original | 186.75 | 105.83 |
| Collection records masked | 266.08 | 42.75 |
| Probes without learned advice | 210.67 | 84.67 |
| Active | 334.50 | 85.83 |
| Simple repeat rule, exploratory | 414.92 | 139.58 |

Active beat shadow in 12/12 and 6/12 respectively. It beat original in 12/12 and 4/12. Learned advice changed 270 and 73 actions relative to the baseline action at those same observations. These counts do not measure how many changes helped. The later comparator uses the original policy except that it attempts another collection after recent collection at a previously successful cell with a positive local signal, no warning and sufficient stock. It skips additional diagnostic trials. It beat active on 23 of 24 layout-capacity combinations. The proposed learner therefore shows no overall superiority to this simpler policy. Costs of probing and quality of decisions are confounded in this last comparison. Retest on new worlds before adopting a replacement.

Active arm, both capacities combined: 100/100 service follow-ups cleared a low reading, versus 0/106 wait follow-ups. This reflects the programmed repair dynamics and measures short-run effects under the protocol. It does not show that Mykyta invented the intervention. One final prediction per completed 200-cut run was still awaiting feedback.

The [raw diagnostic rows](stage3-results.txt) are from the Windows evaluation. Each PANEL line gives capacity, policy, stock by seed in ascending order, then sums of stock, cuts, successes, failed actions, changed decisions, completed trials, evaluated and unscored forecasts, cleared and total service trials, cleared and total wait trials, collection Brier sum, prior sum and count, and the corresponding three low-reading totals. DELTA gives capacity, comparator, mean active advantage and paired win count.
