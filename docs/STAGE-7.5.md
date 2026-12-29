# Stage 7.5 · Fundamental QT conformance audit

[Protocol](STAGE-7.5-PROTOCOL.md) · [Conformance and provenance](stage75/CONFORMANCE.md) · [Raw evidence](stage75/panel.jsonl) · [Summary](stage75/summary.json) · [Fingerprints](stage75/sources.csv)

**Decision — keep the bench, withhold promotion.** Mykyta uses observations of its own performance. The supplied selector failed the registered first-choice forecast criterion in both resource conditions. Its whole-history advantage over two matched fixed schedules depends on starting stock. No change to the organism, historical thresholds, seed selection or published observations was made. This is a retrospective audit with a new protocol frozen before the additional comparisons. These seeds had already been studied.

## What changed the interpretation

Stage 7 compared the selector to B running throughout life. That comparison combined two effects, exposure to the trial schedule and the decision after it. In every cycle the schedule runs A (Stage 6.5 contingent) and B (Stage 5.5 passive) in ABBA order for 128 cuts each. Stage 7 compares net balances with an eight-unit margin and a delivery condition. An inconclusive vote defaults to A. The next 256 cuts apply the choice. The archived shadow always applies A there. We added the missing control that always applies B there, retaining the same trials and costs. This is a fixed choice of controller, not a fixed sequence of actions.

At price four, all three schedules completed six of six lives per row of the following table. Packet counts are totals per schedule. Closing stocks are sums across six separate lives at cut 3000. Larger is better after checking completion and service.

| Opening stock | Packets each schedule | Fixed A after trials | Stage 7 | Fixed B after trials | Stage 7 minus fixed B | Beats both |
|---:|---:|---:|---:|---:|---:|---|
| 100 | 9000 | 6331 | 6973 | 7243 | −270 | No |
| 20 | 8984 | 6191 | 6784 | 6684 | +100 | Yes |

| Opening stock / seed | 701 | 702 | 703 | 704 | 705 | 706 | Wins / ties / losses vs fixed B |
|---|---:|---:|---:|---:|---:|---:|---|
| 100 | −76 | 0 | +63 | −11 | −127 | −119 | 1 / 1 / 4 |
| 20 | +81 | −131 | +128 | 0 | +41 | −19 | 3 / 1 / 2 |

The original whole-life B totals of 6896 and 6500 still imply +77 and +284. At stock 100, retaining ABBA and choosing B adds 347 over B alone, more than the observed +77. At stock 20 it adds 184. The rest is the matched difference in the table. This arithmetic identifies a confounded comparison. It does not identify which part of the exposure helped. All branches evolve their own subsequent state. Reusing seeds across stocks does not create independent populations. No crossover point or general advantage is inferred.

## Did the organism predict its own better continuation?

At each review we forked the same paid state into A and B for 256 cuts under the same guard. A hit requires both complete, strictly higher closing stock and no fewer deliveries for the voted arm. Holds are reported separately. A fallback action is not a forecast.

| Opening stock | 512 | 1280 | 2048 | 2816 | Hits / calls | Holds |
|---|---|---|---|---|---|---:|
| 100 | 4/6 | 3/6 | 1/3 | 4/5 | 12/20 | 4 |
| 20 | 3/5 | 5/5 | 0/5 | 2/5 | 10/20 | 4 |

The first review misses 75% in both blocks. Later reviews are correlated diagnostics. At stock 20, the third review missed every decisive call even though the aggregate life comparison passed. Forecast reliability and total returns answer different questions. Short windows diagnose a mechanism. Whole histories determine the registered system outcome.

All 12 original chains matched at 3000. Each first fork matched the archive. All 48 selected continuations matched their live outcome including chain identity. The last window extends to 3072 only for scoring. The extra 72 cuts never enter life totals. We replayed the extended originals and 12 new B schedules from origin. Alternative branches were computed in memory. Fixed A came from the archived shadow. Observer fork outcomes never entered the vote. The additional control recorded 98 and 132 external differences respectively. These are experimental interventions, not acquired abilities.

## Mathematical verdict

Under MFSR-15 §3 the claim has four distinct obligations.

1. **Representation, partial.** Paid balances and deliveries represent a limited aspect of the organism under supplied controllers. The arithmetic is reproducible. Sufficiency and minimality are open.
2. **Operative use, demonstrated locally.** In the original two blocks 212 and 193 admitted actions differed from the same-state A comparator. Changing actions demonstrates use. It does not prove improved choices.
3. **Independent evaluation, criterion failed.** Observer continuations test the forecasts without feedback. Both primary scores fail. Those continuations share the simulator and its assumptions.
4. **Formation, unestablished.** The organism acquired observations. Designers supplied both methods, objective, order, window, threshold and fallback. No before-and-after test demonstrates acquisition of a previously absent reflective ability.

UO §6.6 requires evidence of recoverability beyond finishing a finite trace. U10 cost closure remains open. The tariff bundles planning and does not separately measure all learning, storage, validation and maintenance costs. With paths held fixed, 100 extra units over 18,000 cuts would erase the low-stock gain, about 0.00556 per cut relative to the matched B control. This is a sensitivity calculation, not a measured charge. U12 governed modification cannot be inferred from switching between supplied methods. QTC §3 D4 requires structural evidence beyond stock differences. No registered diagnostic distance and paired structural measurement establish a productive event here. The attached register separates exact finite operations, supplied mechanisms, heuristic proxies and missing proofs across all stages.

## Evidence repairs

The 6.6 reader allowed a negative off-role count. The Stage 7 reader could accept compensated negative stock, inconsistent choice or reversal counts, missing review or witness data, an empty prefix and inconsistent early termination. Mixed seed inputs could fail with an incidental lookup error. The repaired readers reject malformed evidence and regression tests exercise counterexamples. Existing 6.6 and 7 summaries reproduce without changing historical records.

The balance check covered 461 historical rows, including repeated comparators, with Stage 5 opening stock taken from its protocol where needed. Another 36 rows lacked required fields (six initial probes, six probes and 24 rescue records). They remain outside that check. Stage 5 acquisition in six cases did not satisfy the service criterion. At low stock in Stage 5.5, passive completed 6/6, active at price one 5/6 and at price four 4/6. Earlier counterexamples remain material. The normalized text digest inventory detects changes relative to the supplied manifest. It cannot authenticate the publisher or exclude joint replacement. A consistent report alone cannot replace a replay.

## Decision before another capability

Keep all historical profiles. Do not optimize the eight-unit rule on these seeds. Before another module, record the problem, stakes, existing solution, gap, QT contribution, decision-changing result, simpler explanation, rejection condition and practical decision. The immediate question is whether acquired comparative evidence adds value beyond exposure and scheduling after differential costs.

Freeze fresh worlds and paired seeds before running. Counterbalance ABBA and BAAB, retain both matched fixed choices and whole-life controls, and include a sham with uninformative scores. Log costs of observation, selection, storage and verification separately. Keep hidden evaluation outside the organism. Evaluate whole-life completion, packets and stock before inspecting windows. If the selector fails either matched comparison under the declared conditions, withhold the advantage claim there. If exposure alone suffices, study that effect separately. Require an initially absent capability, subsequent transfer and a registered QTC structural intervention before claiming formation. These are proposed tests, not completed findings. No Stage 8 or genesis is authorized by this evidence.

## Reproduction

Use Python 3.11+ from the extracted project root. AUDIT75.bat checks published evidence only. STAGE7.bat still runs the original policy. The equivalent offline checks and optional full simulation are below. Keep the new file outside docs to preserve its evidence inventory.

```sh
python -m src.mykyta.report75 --brief
python -m unittest discover -s tests -v
python -m src.mykyta.audit75 > fresh75.jsonl
python -m src.mykyta.report75 fresh75.jsonl
```

Use cmd.exe for the redirection on Windows. Compare the last output with docs/stage75/summary.json. A single --seed 701 run of audit75 is useful for inspection only. The full validator expects all twelve rows. No local organism database is required. The audit was run on Linux. Native Windows execution remains unverified.
