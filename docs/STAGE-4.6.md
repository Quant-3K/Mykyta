# Stage 4.6 · Mathematical conformance and repair

**Scope.** Opt-in bench 46 extends profile 4 in the integrated platform. All earlier profiles keep their original transitions. Source baseline [25c82d7](https://github.com/Quant-3K/Mykyta/tree/25c82d74d69568279d887ac408d5ee2a026ed5d9). Reference obligations are UO §4 U1–U12, §5.1 (5.2–5.4), CORE §12.6, RC-6 and SM §14B. The engineering assumptions below apply to this deterministic world only. No genesis or general QT conformance claim.

## Reproduction and rollback

From the extracted repository root, Python 3.11+ with no third-party packages is sufficient. Substitute python3 for py -3 on Linux. Use fresh file names.

~~~powershell
py -3 -m unittest discover -s tests -v
py -3 -m src.mykyta.platform new runs/critical.sqlite --profile 46 --seed 202 --stock 3
py -3 -m src.mykyta.platform run runs/critical.sqlite --cuts 300
py -3 -m src.mykyta.platform audit runs/critical.sqlite --require-policy
py -3 -m src.mykyta.platform open runs/critical.sqlite --profile 46
py -3 -m src.mykyta.recheck
~~~

STAGE46.bat and AUDIT46.bat share runs/stage46.sqlite. Close the local server before auditing. MYKYTA.bat still opens the baseline. No migration or rewriting of old histories. Keep this exact release for reopening profile 46 files. The manifest binds normalized source text for eight decision and transition modules. An incompatible revision fails closed. The build identity does not authenticate the Python runtime or host. Back up histories separately. Never pool restarts as independent lives.

## 4.6.1–3 · What the contract protects

K for this bench requires a funded next activity or a booked collection with at most one unpaid blocked cycle before settlement. The minimum function is continued access to paid action and replenishment. Transmission quotas, mobility at all times, self-discovery, profit and growth are outside this K. Prepared phases retain the authorized cost until apply. The following conditions cover a closed 5×5 grid with no obstruction, successful service restoring 12 moves, no resource theft, immutable sources refilling at least once every nine ticks, capacity at least one and payment of 12 two ticks after a successful collection. A blocked cycle advances the environment for free. Remove any premise and recheck the contract.

The guard receives the public view, built flag and its own execution record. It never looks up the seed, source map, deposits or private role assignment to choose an action. A positive scan remains valid through the next opening because the scan occupies the action and replenishment cannot erase deposits. A positive signal without a warning is reliable under world.signal and world.warning. Either identifies a loaded home. A recorded public hit also establishes a source. For ambiguous evidence, keep the old home. The recorded harvest time is a conservative refill reference. A known loaded home is encoded as already due. Even an empty attempted collection at home resets the waiting bound. Drive is reconstructed from authorized actions.

**Renewal argument, measured after the opening fee.** At home, if up to r more ticks are needed before guaranteed availability, reserve r+2 units. Here r is between zero and nine. Each wait pays for the next opening and decreases r by one. At zero, collect for two. Even starting with exactly two, the next opening can block for one tick. If there is enough for a funded intermediate opening but little else, a wait bridges the gap. At settlement, 12 less the opening fee leaves at least 11. This covers the entire next renewal window. A new positive observation may shorten that window.

At distance d>0, reserve 11+2d, plus five if the remaining drive is below d. Service costs four plus the next opening and restores enough drive for any shortest route (maximum distance eight). A shortest step costs one plus the next opening and decreases d by one. Reaching home with 11 covers the longest wait. Discovering a loaded home en route only relaxes the requirement.

For any alternative to the witness, after its direct fee, keep at least 12 at home or 12+2D+5 away, where D bounds both the old and intended distance. This also covers a stalled move. One opening later the witness bound still holds, including a possible repair. The guard counts no future telemetry income. This sufficient condition can reject viable alternatives. It does not compute a maximal viability region. Invalid, unaffordable and insufficient-margin proposals are replaced before reservation. The ordinary binding and payment path executes the replacement. A malformed or stale command stops the transaction. An assumption failure aborts the write and requires investigation. Database rollback does not establish repair of a physical world.

**Outside the invariant.** Before a source is established, three units after fees can buy three future openings by waiting. This is a finite fallback option for the current decision only. Subsequent choices may leave the region. At lower reserves without a witness, uncovered marks a best-effort bench decision. A physical action can still run and death remains possible. The latest decision label is historical. No guarantee is asserted for initial states, successors or worlds outside the stated conditions.

## 4.6.4–6 · Evidence and limits

- U10 uses a fixed prepaid capacity tariff in model units. The existing one-unit opening pays 1000 milliunits, split into sensing 200, memory 100 plus one per opening prediction-table row, update 150 when a previous forecast is present, planning 200 and checking 150. Unused prepaid capacity is recorded, never credited. Over 200 opening rows aborts. The fixed memory share covers the other bounded grid and port records. Probes, service, network maintenance, movement and collection use their existing separate action charges. The observer, database and offline replay are external. Blocked cycles do no learner work. The tariff is an explicit engineering choice, with no empirical CPU calibration or claim of marginal savings. No live migration or self-modification is enabled.
- U9 has three persistent incident counters for invalid action, price and margin. A replacement increments one counter. Their sum must equal incidents. No debit path exists. Uncovered decisions and differences from the canonical policy have separate counts. This is local positive incident memory. It omits cross-owner transfer, general CC, causal attribution and certified repair debits.
- U1/U3/U11. Every proposal recomputes the deterministic driver on a copy of the same public packet before any replacement. The event retains expected, proposed, selected, reason and witness. Full replay checks them again. The external count means observable disagreements only. A matching external proposal is indistinguishable. The optional strict audit rejects histories with any disagreement. The ordinary audit preserves and verifies intervention histories. A policy comparison cannot prove who actually ran the code.
- U2/U4–8. The reserve argument covers the listed closed-world channels only. Local serialization and replay remain those of Stage 4.5. There is no distributed authority, arbitrary asynchronous delivery, open-world certificate or independent proof assistant verification. U12, endogenous goals, diagnostic dependence under failed optics, and the full SM, QTC and MFSR research questions remain open.

## 4.6.7 · Repeat audit

[Recorded runs](stage46-results.jsonl) are summaries from recheck.run, each with a midpoint reopen and full end replay. These exploratory runs exercise the complete existing policy and simulator. The panel used separate temporary files. The 100,000-cut seed 201 run closed at stock 23,499 on 300,000 transitions. Collection earned 144,168 and transmission 100,000. Total charge was 220,769. No policy difference or substituted action occurred. The matching baseline balance does not demonstrate growth.

| Seed | Opening | Profile 4 final | Profile 46 final | Packets each | Replacements |
|---|---:|---:|---:|---:|---:|
| 301 | 100 | 2497 | 2497 | 5000 | 0 |
| 301 | 20 | 2623 | 2623 | 4999 | 0 |
| 302 | 100 | 2799 | 2799 | 5000 | 0 |
| 302 | 20 | 2627 | 2750 | 4999 | 2 |
| 303 | 100 | 2474 | 2474 | 5000 | 0 |
| 303 | 20 | 2628 | 2628 | 4998 | 0 |

All twelve paired histories reached 10,000 cuts. One observed difference does not establish a benefit across environments. Seed 202 starting at three reached cut 300 with 203 remaining and 12 replacements. At seed 201 with three and no confirmed source, forced north followed by waits exhausted the reserve. This negative control remains in tests/test_conformance.py.

Additional checks cover all nine refill offsets, 7,800 off-home cell and drive combinations at and below their thresholds, a finite sweep of admitted alternatives, the delayed bridge, stale revision rejection, a broken source, policy disagreement, memory overflow and independent cash accounting. These are executable checks under declared assumptions. No result establishes a general survival theorem or measures intelligence.
