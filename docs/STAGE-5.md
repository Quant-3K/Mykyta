# Stage 5 · Endogenous Self-Maintenance

**Decision.** The integrated learner acquired and revised a narrow maintenance dependency on 6/6 switching starts. The prespecified service advantage failed. Two simple competitors also delivered every scheduled packet. Keep both findings. This is a research bench, with no official genesis or general survival claim.

[Protocol frozen locally before runs](STAGE-5-PROTOCOL.md) · [42 histories, summary records](stage5-panel.jsonl) · [Endurance record](stage5-endurance.jsonl) · [Earlier contract](STAGE-4.6.md)

## Run offline

Use Python 3.11+ with no extra packages. Extract to a writable directory. On Windows, STAGE5.bat starts or resumes runs/stage5.sqlite. The board displays health, the learned role, substitutions of hypotheses, leakage and interventions. Tick the role checkbox to reveal the actual role at the last executed cut. A result enters the learner only at a subsequent funded opening. Stop the server before running AUDIT5.bat. Earlier launchers keep their own profiles. MYKYTA.bat still opens the Stage 4 baseline. Back up the database and this version together.

For a faster 3,000-cut run, choose a new path. The audit flag checks that every recorded proposal matches the replayed driver. It does not authenticate the actor.

~~~powershell
py -3 -m src.mykyta.platform new runs/first5.sqlite --profile 5 --seed 501
py -3 -m src.mykyta.platform run runs/first5.sqlite --cuts 3000
py -3 -m src.mykyta.platform audit runs/first5.sqlite --require-policy
py -3 -m src.mykyta.platform open runs/first5.sqlite --profile 5
~~~

New profile 5 histories accept --rule adaptive, frozen, direct or blanket and optional --sham, --stable-role and --stock. Use separate paths. The Stage 4 route change still occurs in the stable auxiliary control. Controls that compute an unused model do so for diagnostics. In particular, the displayed estimate can disagree with frozen action selection.

~~~powershell
py -3 -m unittest discover -s tests -v
py -3 tools/stage5_check.py
py -3 -m src.mykyta.stage5_study --seed 501
py -3 -m src.mykyta.stage5_study
~~~

The check command validates the bundled panel and prints the two decisions. The final command runs all 43 disposable histories, prints JSON lines and removes the temporary databases. Each history has a midpoint restart, full audit and observer scoring replay. Use platform new/run if you want a persistent database. Do not count resumes or replays as samples.

## Mechanism and boundaries

The plant in maintenance.py extends the existing grid, income, delays, drive, optics, network, Stage 3 predictions, Stage 4 learner and 4.6 admission checks. X, Y and Z start at 48. All lose one unit at each apply, including blocked ticks. Their private permutation is seeded independently of action choice. An exhausted active channel causes a loss of up to two unreserved stock units after work, before later income. Depletion follows the ordinary world rules. No special death trigger is added.

A targeted service costs four units in total and one turn. It also performs ordinary drive and optics service. A live auxiliary actuator restores the target to 48 before wear. A sham retains the price and ordinary physical service. The selected target and ordinary action body are bound together in the claim. A reserve substitution drops the auxiliary effect. The former fixed opening budget reallocates 50 milliunits from planning to upkeep inference. No machine-time calibration is implied. The extra leakage is charged separately and checked against the shared ledger. The Stage 4.6 proof assumes no new drain. Its fallback remains a nominal precaution. Even when the nominal threshold is met, Stage 5 reports conditional coverage. The telemetry and resource tasks can compete with repair for both time and funds.

The public driver in upkeep.py receives health, a binary leak observation, its own prior intervention evidence and the existing public packet. It gets no seed, future changes, active role or sham flag. A leak provokes a trial of an expired channel. Only an adjacent observation after a leaking trial can support a role. A leak with a healthy predicted channel revokes it. After recovery, the adaptive driver targets that channel at three remaining units. The regeneration recipe, training rule, threshold, causal candidates and objective are supplied. Learned content is which channel to prioritize and when prior evidence is contradicted. The mechanism does not invent repair actions, its goal or the concept of harm.

The strict audit compares canonical public proposals before guard substitution. Different observers do not enter the driver. Full event histories expose private simulation data to the local operator. Keep those databases local. Revision binding covers the Stage 4.6 computation modules plus maintenance.py and upkeep.py. Switching releases requires a new history or the original code for replay.

## Results

Fixed horizon 3,000 cuts per arm and seed. Packet service after the first change includes every remaining even opportunity, including those missed after exhaustion. Stock and targeted service counts are means across the six starts. Stable uses its entire horizon.

| Rule and actuator | Survived | Service | Mean stock | Mean targeted services | Mean leak loss |
|---|---:|---:|---:|---:|---:|
| Adaptive, live | 6/6 | 100% | 1158.00 | 68.67 | 9.00 |
| Frozen, live | 0/6 | 12.15% | 0 | 20.00 | 578.17 |
| Adaptive, sham | 0/6 | 0% | 0 | 19.50 | 71.00 |
| Frozen, sham | 0/6 | 0% | 0 | 19.50 | 71.00 |
| Direct rotation on leaks | 6/6 | 100% | 400.17 | 175.50 | 351.00 |
| Blanket prevention | 6/6 | 100% | 634.17 | 198.00 | 0 |
| Adaptive, stable | 6/6 | 100% | 1270.83 | 66.83 | 3.67 |

All 12 changes were identified in two or three cuts and followed by a preventive action before the next change or end. Frozen live exhausted its reserve at cuts 806–1040. Both sham arms exhausted it at 80–88, before either change. The SM §13.4 sample survival interaction is (1−0)−(0−0) = 1. This contrast cannot isolate the effect of post-switch learning in the sham arms. Failed interventions can consume time and stock. The service gap versus frozen was 87.85 percentage points, versus each simple rival zero. The required five-point advantage over every comparator was missed. The stock differences are descriptive. Repairs bundle motor and optics service and change later trajectories, so total differences cannot be attributed solely to auxiliary fees.

## Failure control and next question

The deliberately adverse test test_coincident_switch_can_mislead switches the dependency to a healthy third channel at the instant an unrelated channel is serviced. The policy attributes recovery to the wrong target. This is a real identification limit of a before/after observation. Store it as an expected counterexample. A stronger future test should isolate actions from simultaneous recovery and compare with an equally informed short-memory rival. Do not use hidden roles to silently correct the learner. No claim of unique necessity, open-world robustness, full UO compliance or new mathematical proof follows.

## Endurance

The separate seed 201 run reached cut 100,000 with 300,000 transitions, 50,000 packets, 2,225 targeted services, 10 units of leakage and no divergent proposals. Its two changes at 665 and 1532 were identified at 668 and 1535. Closing balance was 100 + 156804 + 100000 − 225894 = 31010. The mature regime was stable for the last 98,468 cuts. This tests continuity under two changes, not perpetual novelty. Do not compare the balance directly with profile 46 because the plant and bundled service differ.
