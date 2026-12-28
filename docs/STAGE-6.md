# Stage 6 · Causal Self-Model

[Protocol fixed locally before evaluation](STAGE-6-PROTOCOL.md) · [Stage 5.5](STAGE-5.5.md) · [Main records](stage6/panel.jsonl) · [Follow-up protocol](STAGE-6-FOLLOWUP.md) · [External intervention](stage6/rescue.jsonl)

**Verdict.** The bench now updates an estimate of what its own actuator can change. The frozen whole-life benefit criterion failed in all four live strata. Keep the previous controls. The new policy is experimental. No official genesis, general intelligence, self-awareness or full QT conformance claim.

## Reproduce offline

Use the extracted release with Python 3.11+ and a writable folder. STAGE6.bat creates or resumes runs/stage6.sqlite with seed 201, stock 100, a one-unit inspection and working actuators. Press Запустити. Each displayed forecast belongs to the numbered action, with scoring one funded observation later. Stop the server before AUDIT6.bat. That launcher requests full replay and the original policy. Keep separate files for different profiles and builds. No migrations. No GPU or downloads.

~~~powershell
py -3 -m unittest discover -s tests -v
py -3 -m src.mykyta.platform new runs/expensive6.sqlite --profile 6 --seed 601 --stock 100 --fee 3
py -3 -m src.mykyta.platform run runs/expensive6.sqlite --cuts 3000
py -3 -m src.mykyta.platform audit runs/expensive6.sqlite --profile 6 --require-policy
py -3 -m src.mykyta.platform open runs/expensive6.sqlite --profile 6
py -3 -m src.mykyta.study6
py -3 -m src.mykyta.rescue6
~~~

Use a fresh path for new. The expensive example terminates at cut 158. Control flags --sham and --stable-role apply at creation. Each study accepts --seed for a single block and emits JSON lines. Compare by seed, starting stock, policy, fee and sham flag. File order may differ. Temporary histories restart at the midpoint when still alive, reopen and replay from origin. Rows include the chain digest. Terminal runs stay terminal. Replay establishes deterministic consistency within this implementation. It cannot establish who supplied a matching command.

## What the model estimates

* MFSR-4 §§6–11. The proposed action, admitted action, realized auxiliary reset and prevention of a leak are different observations. Before apply the engine records conditional forecasts for ordinary service and three equal-price targeted variants, links the selected action to the reserved claim and checks it again at execution. The inherited guard can replace the proposal. Only a funded subsequent opening scores the admitted action. A targeted port returning to 47 against a lower passive decay counts as a reset. Prior health 48 is indistinguishable. Ordinary actions supply no actuator trial. Retrospective necessity uses profile 55 evidence only. Opposite ordinary-service outcomes with identical public histories remain unresolved in the twin test.
* MFSR-5 §§4–7 and 16. The existing public candidate set is treated as uniform and stable for planning. The per-port success estimate starts at two successes and one failure in prior weight. Empirical counters start empty. A next-tick leak occurs under ordinary service when active health is at most one. Targeted service removes the estimated success fraction of that port's contribution. Other actions use ordinary leakage dynamics. Forecasts are conditional estimates in thousandths, never certificates. Hidden role changes can invalidate them. The score is the sum of squared errors in thousandths squared. Divide by one million and by scored openings for mean Brier loss. The miss threshold is 0.5. A final pending forecast is separate from an unfunded observation.
* MFSR-12 §§3–5. Over eight ticks the planner compares no auxiliary repair with a single repair costing four, counting two units per leaking tick. It also evaluates delaying one tick, grouping possible roles by the free leak observation, then choosing one repair or none per group. A paid test additionally partitions by whether muting a port would leak. Compare expected cost against the better of acting now and free observation. Require strict savings above price 1 or 4 and cash of price plus five. The next decision replans. The eight ticks, equal weights, prior, integer truncation and buffer are designer choices. The local estimate omits competing network work, diagnostic scan side effects, the learning value of repairs, terminal risk, future reconfiguration and CPU time. No optimality claim.
* UO §§4–5.1 and QTC §§2,6. Profile 55 retains authority, exposure booking, funded openings and resource ledger. The new calculations use the existing planning allowance without separate hardware metering. Neither structural development nor productive compute is established by a low forecast error. The public driver sees counts, health, inference and ordinary observations. The observer alone checks hidden truth after execution. See causal.py, selfmodel.py, study55.py and test_causal.py.

## Whole lives

Six lives per row, seeds 601–606. Totals include early deaths. Packets count actual deliveries. Loss is realized leakage over the observed lifetime. A shorter life can mechanically reduce loss. Passive pays no diagnostic charge and is the shared reference for both prices.

| Start | Policy | Price | Completed | Packets | Final stock | Loss | Inspections | Targeted repairs |
|---:|---|---:|---:|---:|---:|---:|---:|---:|
|100|55 passive|–|6|9000|7448|60|0|414|
|100|55 active|1|6|8994|7014|60|96|414|
|100|6|1|6|9000|6731|44|53|442|
|100|55 active|4|6|8994|6726|60|96|414|
|100|6|4|0|436|0|1169|0|0|
|20|55 passive|–|6|8983|6980|60|0|414|
|20|55 active|1|5|7507|5762|94|82|345|
|20|6|1|6|8983|6120|44|53|442|
|20|55 active|4|3|4595|3356|136|61|209|
|20|6|4|0|222|0|372|0|0|

Cheap inspections preserved delivery relative to passive and reduced leakage, yet left 717 and 860 fewer units respectively. Stage 6 recorded 33 classification misses on 17,994 scored decisions in each cheap stratum. At price four it recorded zero misses in both live strata while all lives ended early. Correct predictions can coexist with total control failure. The stock-100 sham comparison yielded zero completions for both passive and cheap Stage 6, with 250 versus 475 packets respectively.

Seed 201 separately reached 30,000 cuts, 15,000 packets, 7,178 stock and 8 units lost. Five misses on 29,999 scored forecasts, one pending. This checks persistence and replay on one trajectory. It does not rescue the failed comparison.

## Failure analysis and separate intervention

With three equally plausible depleted ports, even eight full ticks of leakage yield at most 16 × 0.666 / 3 = 3.552 units in modeled expected savings for one blind repair. It costs four. Once all three ports have expired, muting any one of them yields the same leak and no information. A planner that discounts the information from repair itself can remain stuck indefinitely. No guard rejection is needed to explain the refusal. The driver cannot discover the effectiveness of an action it never tries.

On fresh seeds 611–616, price four and stock 100, an external driver tried an untested expired candidate when already leaking and otherwise inactive on auxiliary maintenance. With live actuators there was exactly one divergent proposal per life. The originals finished 0/6 with 410 packets. The intervention finished 6/6 with 9,000 packets, 921 targeted repairs, 80 loss and 4,776 remaining stock in total. With sham actuators both groups finished 0/6. The intervention spent 18 attempts across six lives, delivered 423 packets against 410 and lost 1,090 against 1,046. Three sham lives ended sooner, two later and one at the same cut. The strict original-policy audit would flag these interventions. They are intentionally outside the launcher. This comparison cannot distinguish the benefit of an initial reset from subsequent learning or a simple fixed fallback.

## Engineering record

The first evaluation stopped four blocks (601, 603, 604, 606) with “Missing or stale intervention”. A zero-stock bridge awaiting a payment has no proposed action. After settlement the scorer expected a forecast for that blocked tick. The corrected engine censors the prior unobservable outcome, marks the non-decision and skips scoring exactly that tick. [Partial records before repair](stage6/initial.jsonl) are excluded from all tables. The whole protocol was rerun with the same criteria. Tests include that bridge, terminal censoring, substitution, mismatched binding, failed actuator feedback, equal public histories, information price, replay and the separate rescue rule. An additional dashboard check with seed 61 at price four exhausted stock at cut 100. Seed 601 at price one advanced through cut 101 and passed strict replay.
