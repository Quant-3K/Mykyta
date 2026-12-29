# Stage 7 · Functional Self-Reflection

> **28 December 2026 — [Stage 7.5 audit](STAGE-7.5.md).** The original B comparator ran throughout life. With the same trial schedule, fixed B beats the selector at stock 100 and loses at 20. The original use test stands. General superiority and formation remain unestablished.

[Registered protocol](STAGE-7-PROTOCOL.md) · [Replay summaries and branch evidence](stage7/panel.jsonl) · [Computed criteria](stage7/summary.json) · [Stage 6.6 audit](STAGE-6.6.md)

**Decision.** The mechanism passes the registered use test in both starting-stock strata. The first-choice prediction criterion fails in both. Keep the profile experimental. The supplied mechanism acquires comparative observations and uses them. The evidence does not demonstrate the full causal contract for functional self-reflection.

## Offline use

Extract to a writable folder. Python 3.11+, standard library, CPU only. On Windows STAGE7.bat starts or resumes runs/stage7.sqlite with seed 201, stock 100 and diagnostic price four. Press Запустити. The first four completed exposure blocks appear on the funded opening at cut 512, visible after 513 steps. Stop the console before AUDIT7.bat. That launcher checks full replay and canonical proposals. Keep the release with its histories. No migration of previous profiles.

For a short demonstration on a fresh path, run the following commands. At cut 600 the display shows the review and an example where it affected an admitted action.

~~~powershell
py -3 -m src.mykyta.platform new runs/demo7.sqlite --profile 7 --seed 701
py -3 -m src.mykyta.platform run runs/demo7.sqlite --cuts 600
py -3 -m src.mykyta.platform audit runs/demo7.sqlite --profile 7 --require-policy
py -3 -m src.mykyta.platform open runs/demo7.sqlite --profile 7
~~~

For the evidence check and a fresh study use the following. A full replication takes longer than the summary check. Use --seed 701 on study7 for a single paired block. The summary command expects all 49 main rows. Each comparison embeds both continuations. Temporary research databases are discarded after replay. Store personal runs separately.

~~~powershell
py -3 -m unittest discover -s tests -v
py -3 -m src.mykyta.report7
py -3 -m src.mykyta.study7 | Out-File -Encoding ascii replication7.jsonl
py -3 -m src.mykyta.report7 replication7.jsonl
~~~

## What the organism can change

The functional boundary is one persistent bench history. Two supplied controllers share its public experience, body, governor and ledger. A is the Stage 6.5 contingent policy. B is the Stage 5.5 passive policy. Both can repair. The learned content is the observed difference in performance during this life. The policies, timing, threshold and fallback were supplied by the designer. No rewards for curiosity or penalties for repairs were added. The controller cannot read the hidden role, simulator schedule, paired outcomes or seed.

Four 128-cut blocks run A, B, B, A. The clock, stock after opening settlement and cumulative delivery count are the measurement interface. The comparison uses changes between funded openings. Recorded cash includes income, maintenance, ordinary work and leakage. Payments may cross a block boundary. A block containing missing openings or external proposal divergence cannot certify a choice. Independent safety substitutions are part of the outcome. A review uses the current four records. It favors an arm with at least eight additional stock units and no fewer packets over equal total exposure. Otherwise it abstains and defaults to A. A missing or stale review cannot select B. The next 256 cuts use the chosen policy. The next cycle collects fresh evidence. The most recent decision persists for display, while event history preserves older decisions. The shadow arm measures and records the same way and uses A for every choice window.

**Example.** In seed 701 with stock 100 the four balance changes were +90, +116, +75 and +73. Each block delivered 64 packets. B gained 28 more units during evaluation. At cut 574 the result led to probe/D while A would have serviced X. From the common funded opening at 512 the B continuation ended at stock 537 and A at 519, both with 384 cumulative packets. At the end of this entire life, however, the always-passive control retained 1318 and the reflective policy 1264.

## Evidence and limitations

The MFSR-15 §3 contract separates representation, causal evaluation, operative use and formation. The persisted four-row carrier can be decoded and independently checked. The model uses historical differences to predict the direction of the next comparison. A scheduled experiment is not a simultaneous counterfactual. Experience, depletion and income carry between blocks. Only the evaluator forks an identical SQLite prefix after the first review, runs both guarded alternatives for 256 cuts and checks that the chosen continuation reproduces the live chain exactly. Forced alternatives are marked as external when they differ. Both are replayed. No fork data is returned to the live organism.

A public evidence substitution test holds the current packet fixed and exchanges two coherent histories with opposite balance rankings. The downstream proposal changes. A separate test compares guard admissions using a cloned real state. The dashboard count compares B with the A preview at the same input, only in use windows. It excludes the scheduled B exposures. A reversal counts successive opposite decisive verdicts, ignoring intervening abstentions. Neither count measures improvement by itself.

The registered target concerns these two strategies and this world. No self-invention, recursive rewriting, consciousness, full MFSR formation or full QT conformance follows. Profile 7 uses the existing planning tariff. Extra CPU and storage are not separately priced. The 3000-cut endpoint truncates the fourth use window. No seed was excluded. Whole-life comparisons are descriptive, paired and small. Prediction was tested only at the first review, so subsequent reversals remain unvalidated as forecasts.

## Whole-life comparison

Each row totals six matched histories, seeds 701–706, with working actuators and inspection price four. The shadow measures the same strategies but follows A in the choice window. Arms retain their own resulting states. Delivered packets and ending stock are whole-life totals.

| Start | Controller | Completed | Packets | Final stock | Targeted repairs | Leakage |
|---:|---|---:|---:|---:|---:|---:|
|100|Reflective|6|9000|6973|449|66|
|100|Shadow|6|9000|6331|520|102|
|100|A alone|6|9000|6119|873|76|
|100|B alone|6|9000|6896|412|56|
|20|Reflective|6|8984|6784|446|56|
|20|Shadow|6|8984|6191|520|102|
|20|A alone|6|8984|5633|873|76|
|20|B alone|6|8984|6500|412|56|

The operational criterion passed in both strata. At stock 100, use changed 212 admitted choices against the same-input A preview, with five preference reversals. At 20, counts were 193 and seven. The gain over shadow was 642 and 593 units respectively. The advantage over B alone was smaller, 77 and 284 units, with higher stock in only three and four of six pairs respectively. In seed 706 at stock 20, B alone retained 236 more. Survival was identical for all four arms. This comparison cannot establish general superiority or better viability outside this panel.

### Same-prefix first-choice evidence

Each pair gives actual final stock at cut 768 after choosing A or B from a shared state at cut 512. A hit requires strictly more stock without fewer deliveries. The prediction comes from the four preceding blocks. No abstention is counted as a hit.

| Seed | Stock 100, A / B | Verdict | Stock 20, A / B | Verdict |
|---:|---:|---|---:|---|
|701|519 / 537|B hit|456 / 462|B hit|
|702|492 / 522|B hit|412 / 508|B hit|
|703|505 / 498|B miss|400 / 391|Hold|
|704|440 / 455|B hit|375 / 360|B miss|
|705|537 / 455|B miss|470 / 455|B miss|
|706|462 / 568|B hit|387 / 437|B hit|

The registered 75% hit requirement was missed with 4/6 and 3/5. All decisive first votes favored B. In this first window an unconditional B choice would have matched each decisive choice. The one abstention defaulted to A. No first-window evidence establishes discrimination between two directions of preference. A useful next comparison would evaluate every review from matched prefixes against always choosing B in use windows and vary the exposure order. Do not retrospectively change the current threshold.

### Persistence and controls

Seed 201 reached 10000 cuts with 5000 packets, 3445 stock, 238 targeted services and 12 leakage units. It recorded 13 comparisons, four reversals and 85 admitted differences versus the A preview. The shadow ledger can record preference changes even though it ignores them. Negative controls cover insufficient margins, a packet veto, external contamination, stale data, blocked substitution, tampered action binding and incorrect hit labels. Swapping actual opposite reviews at cut 1280 in a common test packet changes the reflective proposal and leaves the shadow proposal unchanged.
