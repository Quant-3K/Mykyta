# Stage 5.5 · Viability, Uncertainty & Causal Repair

[Locally frozen protocol](STAGE-5.5-PROTOCOL.md) · [Low-stock extension](STAGE-5.5-FOLLOWUP.md) · [Stage 5 baseline](STAGE-5.md)

**Scope.** Profile 55 retains the Stage 5 plant, grid, network, wear, delays and protection layers. The new controller explicitly records ambiguity, books current leakage and can buy a diagnostic contrast. A return plan is finite. It does not establish indefinite renewal, full UO conformance or endogenous discovery of the diagnostic tool.

## Offline use

Python 3.11+, standard library only. Windows launchers STAGE55.bat and AUDIT55.bat share runs/stage55.sqlite. Stop the server before auditing. The default board uses the active research arm with a one-unit diagnostic. The default generic launcher remains unchanged. Keep this release for its histories. New rules use their own schema and revision, without migration of profiles 5 or 46. Keep private databases outside Git.

~~~powershell
py -3 -m src.mykyta.platform new runs/paid55.sqlite --profile 55 --seed 551 --stock 100 --rule active --fee 3
py -3 -m src.mykyta.platform run runs/paid55.sqlite --cuts 3000
py -3 -m src.mykyta.platform audit runs/paid55.sqlite --require-policy
py -3 -m src.mykyta.platform open runs/paid55.sqlite --profile 55
~~~

Use a fresh file and --rule passive for a no-probe control. --fee is an extra charge of 0 or 3 on top of the one-unit scan. Optional --sham disables physical auxiliary restoration. --stable-role keeps the auxiliary role fixed. Only new histories accept control parameters. The strict audit detects divergent proposals, not the identity of the operator who supplied a matching one.

## Contract and evidence

**Reserve and fallback (UO §§4–5.1).** At a funded opening the existing price is augmented by the explicit diagnostic surcharge if any. An exposure reserve is the smaller of remaining cash and two units whenever any auxiliary channel can expire at this apply. Its value is zero otherwise. The sealed outer claim binds the nominal inner claim, action, base price, surcharge and exposure. Inside one transaction the normal work fee and realized loss are charged once. Unused exposure becomes free. The cumulative booked amount less release equals actual loss after settlement. A blocked cycle has zero free stock and cannot leak value. Old deferred receipts settle before the next opening. There is no borrowing against unearned transmission income.

For n successive effects and minimum public health h, a conservative loss bound is twice max(0, n − max(0,h−1)). Wear happens before the leak, including on a repair step. The calculation assumes any channel can be essential and gives no credit for auxiliary repair. The chosen role and diagnostic confidence have no authority over admission. The independent threshold check includes the established shortest path, potential motor service, refill waits and intervening opening charges. Distance d, motor service indicator b and remaining refill delay r give max(d+b,r) exposure steps before the next collection. The nominal Stage 4.6 floor is retained at every prefix. A successful collection can exhaust the balance and bridge one blocked cycle before the contracted payment of 12 at t+2. The guarantee ends at that receipt. This may be insufficient to finance another complete recovery.

When considering a different action the final version advances the known cell, drive and last possible depletion by one step, then prices the resulting return path. No new source is assumed. The guard can substitute the existing witness. Without a known source, three openings of waiting are priced where possible. When even the witness is unfunded the scope is uncovered. The research bench may still run and die. Return, settlement and three denote options available at the decision, never a promise that a policy can keep delaying recovery forever. Faults outside the specified world and broken motor service require a new contract.

**Inference (MFSR-2 §13, MFSR-4 §§8–11, MFSR-9 §13).** At the next funded opening the learner keeps all channels whose post-wear health agrees with the binary leak. It reopens the set every tick because roles may change silently. For a targeted service it compares each compatible role with ordinary service on that same cut using the target's pre-service health. Only unanimous alternatives support a definite necessity verdict. No recovery, unresolved, necessary and not necessary are distinct. Necessity concerns that single tick. Preventive maintenance can be useful later even when unnecessary immediately. No later observation relabels the past. Historical receipts remain in the event log.

The optional inspect operation consumes a standard scan, one turn and any surcharge. A simulator-supplied sensor returns whether forcing the selected channel to zero on a private copy would produce a leak at the same cut. It reads the private mechanism only inside the simulator. It never writes auxiliary health and never sends a role label, schedule or seed to the driver. When the original system is already leaking this contrast cannot isolate a cause. One nonleaking contrast can also leave two alternatives. The ten-cut query interval, candidate catalogue, scan capability, ordinary repair and timing rules are supplied. Stage 5's experience tracker still runs for compatibility as shadow data. Profile 55 decisions and displays use the separate inference record. Observer scoring compares with private truth after execution and never feeds the result back.

**Pricing (QTC §6).** A test costs 1 or 4 total plus the shared opening slot. The surcharge has its own meter. The scan is counted once inside ordinary effects. Test cost is a subtotal, not an additional charge. The opening slot remains a model tariff including reasoning. The price of maintaining additional hypotheses is not calibrated to CPU use. Active inspection also changes sensor readings, opportunities to assemble or work and later behavior.

## Audit fixtures

The two seeded layouts 60 and 75 share 546 identical public packets in the controlled fixture. Both choose service/Z on cut 544, retain Y and Z and report unresolved at opening 545. Inspect/Y then distinguishes the current Y and Z worlds at cost one. The earlier verdict remains unresolved. The historical difference is checked using a separate ordinary-service branch. The matched prefix includes externally supplied actions and is not an autonomous acquisition rate.

The [initial build](https://github.com/Quant-3K/Mykyta/commit/690f3affa0a6322e3eabf962c8f93d47abc440e4) over-reserved nine waits after a choice even on a loaded cell. It changed the prefix and rejected a useful repair. All four branches ended at cut 65. The correction uses the known refill reference. In the [repeated stress test](stage55/probes.jsonl), the 47-wait prefix has no replacements. At cut 47 wait books 2 and loses 2. X, Y and Z each book 6 including 2 potential loss. X releases 2. Y and Z lose 2. With subsequent requested waits, X reaches cut 85 with 9 left, wait exhausts at 58, Y and Z at 60. No role was supplied to the guard. This restores an available option under a controlled choice, not autonomous rescue of all four branches.

## Whole histories and costs

[First implementation](stage55/initial.jsonl) · [Initial stress](stage55/initial-probes.jsonl) · [Corrected panel](stage55/panel.jsonl) · [Additional low-stock starts](stage55/low.jsonl)

Each row uses six matched starts. Horizon 3000. Means include failures, including zero service after depletion. The corrected panel reruns the original seeds after the reserve fix. Treat it as engineering replication on known cases. The initial and corrected runs are not independent samples.

| Seeds | Start | Rule | Finished | Mean stock | Mean packets / 1500 | Mean test cost |
|---|---:|---|---:|---:|---:|---:|
| 551–556 | 100 | Stage 5 | 6/6 | 1135.83 | 1500 | 0 |
| 551–556 | 100 | Passive | 6/6 | 1089 | 1500 | 0 |
| 551–556 | 100 | Active, price 1 | 6/6 | 1130.33 | 1499 | 16.33 |
| 551–556 | 100 | Active, price 4 | 6/6 | 1065 | 1499 | 65.33 |
| 551–556 | 20 | Active, price 4 | 4/6 | 685 | 1005.50 | 49.33 |
| 557–562 | 20 | Passive | 6/6 | 1132 | 1497.17 | 0 |
| 557–562 | 20 | Active, price 1 | 5/6 | 868.50 | 1250.17 | 12.67 |
| 557–562 | 20 | Active, price 4 | 4/6 | 691.50 | 1002 | 43.33 |

At 100 units, active inspection reduced the average number of unresolved current observations from 150.67 to 141.33. It did not improve packet service. In the exploratory low-stock comparison the active arms lost more histories than passive. The six pairs cannot establish a universal price threshold. Timing and interference with ordinary work are part of the intervention. The active profile is an experimental option, not a recommended universal policy.

## Reproduction

~~~powershell
py -3 -m unittest discover -s tests -v
py -3 tools/check_stage55.py
py -3 -m src.mykyta.probes55
py -3 -m src.mykyta.study55 --seed 551
py -3 -m src.mykyta.study55
py -3 -m src.mykyta.low55
~~~

The check tool validates the saved summaries. Study runners generate disposable integrated histories with midpoint reopen and full end replay. They check the actual role against each candidate set and verify every definite attribution against the same-cut ordinary-service alternative. Summaries include the final event-chain digest. Keep independent long histories using the platform commands. A full replay takes time proportional to the history.

## Endurance and decision

[Initial replay](stage55/initial-endurance.jsonl) · [Corrected replay](stage55/endurance.jsonl). Seed 201 reached 100000 cuts and replayed 300000 transitions. Stock 31564 equals 100 + 156780 + 99998 − 225314. The exposure ledger booked 199810 cumulative units and released 199800, with 10 actual loss. These amounts are sums over time, not simultaneous balances. There were 15 paid inspections and 49999 of 50000 transmissions. Among 99999 processed observation updates, 99864 had a unique compatible role and 135 remained ambiguous. Two historical repair attributions stayed unresolved at evaluation. No false definite claim triggered an audit failure in these runs.

The finite exposure and attribution checks passed. Broader viability is still open. Before expanding authority, evaluate an explicit value-of-information rule against the passive comparator under constrained budgets. Preserve the early terminal histories. No Stage 6 authority is enabled.
