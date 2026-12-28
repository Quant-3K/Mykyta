# Stage 6.6 · Integrated Viability & Self-Maintenance Audit

[Protocol frozen locally before execution](STAGE-6.6-PROTOCOL.md) · [Stage 6.5](STAGE-6.5.md) · [Individual results](stage66/panel.jsonl) · [Aggregates](stage66/summary.json)

**Decision.** Retain the Stage 6.5 mechanism as a research option. The audit found an avoidable maintenance cost at block level, a timing constraint under low reserves and no operational evidence of strategic self-diagnosis. The audit policies are external interventions. No change was made to the production of proposals, guard, world, prices, revisions or previous histories. No official genesis or full QT conformance claim.

## Offline use

Extract into a writable folder with Python 3.11+ and the standard library. AUDIT66.bat checks the released summaries and displays paired results. It does not rerun the world. STAGE65.bat continues the original organism. AUDIT65.bat replays its own local history after closing the server.

~~~powershell
py -3 -m unittest discover -s tests -v
py -3 -m src.mykyta.report66 --brief
py -3 -m src.mykyta.audit66 --seed 655
py -3 -m src.mykyta.audit66 | Out-File -Encoding ascii audit66.jsonl
py -3 -m src.mykyta.report66 audit66.jsonl --brief
~~~

The last two commands regenerate all 60 rows and check them. The study uses temporary Track histories with an intermediate close and reopen, full replay and accounting checks. A terminal history stays terminal. The summary checker reconciles totals, historical chains and fork prefixes. Only the full study executes replay. JSON lines contain summaries and selected traces, with trace columns cut, request, selected action, guard issue, post-action stock and leak. Counts of external divergences refer to decisions, not guard substitutions. All amounts are simulated stock units.

## Findings

### 1. Why service demand grew

At stock 100, seeds 651–656, 941 targeted services included just six from the added contingent trial branch. The inherited Stage 6 logic selected 935. In 838 cases there was no current leak, more than one possible role and the target had health above one. Of all 941 services, 541 targeted a port other than the active one at that cut. This last classification requires observer truth. Neither count alone measures wasted repairs. Resetting a currently inactive port may matter later, and ordinary service also restores other functions.

The controller separates physical reset success from candidate roles, yet repeated successful resets can increase willingness to repair while the active role remains ambiguous. A targeted regression holds three candidates fixed, with health 2, 30 and 30. With four observed successes and no failures the estimated rate is 857 thousandths. The eight-tick expected saving from a blind repair is 14 × 0.857 / 3, just below four. With five successes the estimate becomes 875 thousandths and exceeds the price threshold. The proposed action changes. A healthy reset alone does not identify the active port. Preventing expiry can keep multiple ports consistent with observations. See causal.plan, hypotheses.update and tests/test_audit66.py.

The external defer arm replaces only inherited preventive proposals with more than one candidate and target health above one, when no leak is observed. It returns control to the ordinary public driver at that cut. The contingent trial, reactive choices and admission checks remain in force. Subsequent work, observations, income and even diagnostic purchases can change. This estimates the total effect of a policy change, not a fixed price saving for every withheld action.

Each row totals six lives with price four. Completion means reaching cut 3000. The fresh block was reserved for the paired comparison with the unmodified profile. All 24 original and passive reference digests matched the Stage 6.5 release.

| Seeds | Start | Arm | Completed | Packets | Targeted | Leakage | Final stock |
|---|---:|---|---:|---:|---:|---:|---:|
|651–656|100|65|6|9000|941|82|5828|
|651–656|100|Defer|6|9000|447|62|6729|
|651–656|100|Passive 55|6|9000|413|56|7262|
|651–656|20|65|5|7512|800|82|4477|
|651–656|20|Defer|5|7512|374|72|5125|
|651–656|20|Passive 55|5|7512|343|64|5511|
|661–666|100|65|6|9000|991|108|5569|
|661–666|100|Defer|6|9000|448|68|6692|

The deferral criterion passed in each block. Passive retained more stock in both historical blocks. The deferral driver diverged 29, 25 and 27 times respectively. Small numbers of changes altered many later choices. The stock reconciliation below uses positive signs for contributions to the advantage of deferral over profile 65. Packet income was unchanged. Other spending includes ordinary actions, openings and inspections.

| Seeds / start | Repair savings | Leakage savings | Change in collection income | Other spending contribution | Net stock change |
|---|---:|---:|---:|---:|---:|
|651–656 / 100|1976|20|−480|−615|+901|
|651–656 / 20|1704|10|−480|−586|+648|
|661–666 / 100|2172|40|−444|−645|+1123|

Compared with passive at stock 100, profile 65 spent 2112 more on targeted service and 26 more on loss, offset by 656 less in other spending and 48 additional collection income. The net deficit was 1434.

### 2. Could the failure at cut 60 have been avoided?

Seed 655, initial stock 20, price four. Nine forks have the same history up to the proposal at cut 47. Each changes at most one request. The unchanged X branch reproduces the original final digest. There is no forced execution.

| Request at 47 | Admitted | Final cut |
|---|---|---:|
| Wait | Wait | 60 |
| Collect | Wait under exposure guard | 60 |
| Ordinary service | Ordinary service | 62 |
| Inspect X, Y or Z | Requested inspection | 62 each |
| Service X or Y | Requested repair | 60 each |
| Service Z | Service Z | 3000 |

The successful Z branch finished with stock 934 and 1491 packets. After X, each of the three service requests at cut 48 was replaced by wait for exposure. Later, Y was admitted at 53, and Z blocked at 54–57. The original exhausted its resources. This shows that one admissible trajectory existed and that the follow-up imagined by the local planner could be unavailable. It does not prove a guard defect, that relaxing the guard would save the organism, or that a strategy guarantees survival.

In a separate structural test, permuting the active port at origin leaves the entire 48-packet public history identical through the decision at 47. The deterministic policy chooses X in all three cases. Only the X-active case avoids the immediate leak. The successful Z intervention used hindsight. A paid inspection at 47 is already too late to resolve these depleted ports through muting. Earlier diagnostics and reserve management remain untested here.

### 3. Can Mykyta identify its own inefficiency?

The policy receives observed reset counts, health, ambiguity, leak, fees and ordinary observations. It can respond to actuator failures. Its self-model projection exposes only counts from that model. Changing recorded prediction misses and aggregate trial statistics alone leaves the public packet identical in a matched test. No active path maintains paired whole-life costs or switches policy on evidence of strategic waste. Historical reports and the dashboard are observer tools.

The external warning flags the first preventive targeted proposal at health above one under ambiguity. A positive outcome requires fewer targeted repairs and higher final stock without a drop in completion or packets in that pair. For seeds 651–656 at stock 100, four flags were useful and two were false positives. At stock 20 there were three useful flags, two false positives and one true negative. On fresh seeds five were useful and one was a false positive. In fresh seed 664, deferral cut 109 repairs yet ended with 125 less stock. This signal cannot certify waste or justify automatic switching in every life. The pre-specified endogenous diagnosis criterion failed.

### Scope and next decision

The interpretation follows MFSR-4 §§6–11 for attribution, MFSR-5 §§4–7 for feasible continuations, MFSR-8 §§4–8 for indistinguishable evidence and MFSR-12 §5 for opportunity costs. The guard remains independent under the existing UO resource contract. These are implementation checks of a bounded model. CPU costs are not metered separately. Trials are deterministic and paired. Six seeds per block do not establish population effects. Before promoting a permanent policy change, test whether earlier information or reserving capacity for a second action improves survival on new difficult histories while retaining delivery, and compare against passive maintenance.
