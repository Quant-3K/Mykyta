# Stage 6.5 · Endogenous Exploration & Viability

[Locally frozen protocol](STAGE-6.5-PROTOCOL.md) · [85 individual histories, summary rows and replay digests](stage65/panel.jsonl) · [Previous failure and external control](STAGE-6.md)

**Decision.** Keep profile 65 as an experimental branch. Both expensive diagnostic strata passed the mechanism criterion. Neither met the operational superiority criterion. The evidence supports a narrow effect of contingent planning. It does not show discovery of the planning algorithm, general intelligence, full Quant-Trika conformance or a need for reflection in all viable systems.

## Run locally

Extract to a writable directory. Use Python 3.11+ with the standard library. Windows STAGE65.bat creates or resumes runs/stage65.sqlite. Press Запустити. The new section displays the most recent trial, proposed and admitted action, model savings against deferral and estimated value of conditioning later actions on observations. Values are conditional estimates in stock units. The default seed is 201, stock 100, diagnostic price four. Pause and stop the server before AUDIT65.bat. Earlier histories retain separate identities and revisions.

~~~powershell
py -3 -m unittest discover -s tests -v
py -3 -m src.mykyta.platform new runs/low65.sqlite --profile 65 --stock 20 --seed 655 --fee 3
py -3 -m src.mykyta.platform run runs/low65.sqlite --cuts 3000
py -3 -m src.mykyta.platform audit runs/low65.sqlite --profile 65 --require-policy
py -3 -m src.mykyta.platform new runs/fixed65.sqlite --profile 65 --seed 651 --rule fixed
py -3 -m src.mykyta.platform run runs/fixed65.sqlite --cuts 3000
py -3 -m src.mykyta.study65
~~~

Use fresh paths for new. Fee 0 or 3 adds to the base inspection charge of one. --sham disables auxiliary restoration. --stable-role disables rewiring. The study accepts --seed 651 through 656 for one block or 201 for endurance. Temporary SQLite histories close and reopen at half horizon, then replay in full, including early terminals. Compare JSON lines by seed, stock, arm, price and live flag. The released evidence contains summaries and chain digests. Regenerate local event histories through the CLI. The external rescue uses the separate study driver, and deliberately fails the original-policy criterion.

## What changed

MFSR-4 §§8–11, MFSR-5 §§4–7 and MFSR-12 §5 motivate the separation of admitted intervention, public feedback and subsequent decision. UO §§4–5.1 informs the independent resource guard. Profile 65 inherits the Stage 6 plant, priors, update, reservation, actuator feedback and retrospective uncertainty. It never reads the active role, actuator switch, layout, schedule or seed. The observer separately checks actual roles, exposure and definite retrospective claims.

The designer added a finite planning option only when Stage 6 selects neither a targeted repair nor a diagnostic. It uses the same eight ticks and equal candidate weights. At each of the first three ticks it evaluates deferral and one repair per remaining candidate. Within a rollout each port can be tried once. Per-port response probabilities come from Stage 6 public counts, truncated to thousandths. The local objective counts repair cost four and leakage two per tick. A reset lasts beyond this horizon. Alternatives share the same conservative cash test, reserving up to two loss units and one next opening between decisions. Eighteen units cover three repairs with two intervening gaps. The guard retains ultimate authority.

The contingent planner groups possible futures by visible reset and leak before optimizing the next choice. The fixed planner optimizes a sequence without seeing intermediate results. Both replan from public data on the next real tick. Deferral wins ties. If no immediate repair wins, the ordinary organism driver continues its other work. There is no reward for curiosity, prescribed first attempt or forced action on leakage. Alphabetical ordering breaks equal repair ties. Strict replay checks proposal divergence, including the difference between an external override and an independent guard substitution.

For three equally depleted ports at the initial prior the fixed optimum tolerates 16 units of leakage. The contingent optimum estimates about 15.564 total cost. It can stop after a successful recovery or redirect effort when restoring one port leaves the leak. The resulting 0.436-unit difference is a local forecast. It cannot be booked as actual income. The advantage can vanish when only one attempt is affordable. The independent test enumerates latent role and all eight actuator-response vectors before the first action. It matches both first choice and exact scaled costs including deferral in 120 cases.

## Whole lives

Each row covers six paired seeds 651–656 at 3000 cuts with diagnostic price four and working actuators. Totals include deaths. Leakage accumulates only while alive. Passive 55 never purchases diagnostics. Rescue uses one external divergent proposal per life. Every autonomous arm had zero divergences.

| Stock | Policy | Completed | Packets | Final stock | Loss | Targeted repairs |
|---:|---|---:|---:|---:|---:|---:|
|100|Stage 6|0|436|0|1156|0|
|100|65 fixed|0|436|0|1156|0|
|100|65 contingent|6|9000|5828|82|941|
|100|55 passive|6|9000|7262|56|413|
|100|6 external rescue|6|9000|5634|88|926|
|20|Stage 6|0|274|0|571|0|
|20|65 fixed|0|274|0|571|0|
|20|65 contingent|5|7512|4477|82|800|
|20|55 passive|5|7512|5511|64|343|
|20|6 external rescue|5|7512|4522|92|800|

One extra trial per expensive live contingent life was admitted, different from the fixed choice. Subsequent repairs used the inherited policy. Passive ended with 1434 and 1034 more stock respectively. The new branch made many more repairs. The total gap also depends on income and displaced work. The comparison cannot establish a unique cause for the gap.

At price one with stock 100 both Stage 6 and 65 completed all six lives with 9000 packets, 6714 stock, 54 loss, 444 targeted repairs and 66 inspections. No additional trials were triggered. With sham actuators at price four, stock 100, neither completed a life. Stage 6 delivered 436 packets with 1156 loss and zero repairs. Profile 65 delivered 466 with 1279 loss and 12 attempts. Two of six sham lives ended earlier under 65. A separate seed 201 reached 10000 cuts, 5000 packets, 2236 stock, 20 loss, 624 targeted repairs and one additional trial.

## Failure at seed 655

At stock 20 the first trial on X at cut 47 restored X but left leakage. The controller proposed Y at cut 48. The exposure guard substituted wait. Further margin substitutions delayed Y until 53. It restored Y but the leak persisted. Z was proposed at cuts 54–57 and blocked each time. Terminal cut 60 also occurred with passive and external rescue. The fixed and Stage 6 arms lasted to cut 66 before exhausting stock. A regression test retains the failure.

The rollout models auxiliary resources only. It assumes stable role, independent actuator outcomes and future access to actions within its cash test. It omits guard admission, movement, income, other work and the actual CPU cost of planning. Future planned actions are hypothetical and replanning can differ. A next investigation should determine whether checking admissibility of later actions would have changed the first decision without relaxing protection. This release leaves those limits explicit.
