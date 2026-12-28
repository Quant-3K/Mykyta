# Stage 2 · BENCH-WORLD

Run STAGE2.bat with Python 3.11+ on Windows. The local server opens the tokenized URL printed in the terminal. Choose --port 0 for an available port. Keep one tab open. Each authorized POST advances one cycle, including when the page is in auto mode. Pause stops new requests. A cut already in flight may finish. Use Ctrl+C to close the server. Do not share the URL. No cloud model, external assets or third-party Python packages.

## Reproduction

From the extracted repository root, use fresh database names. Existing runs continue their own history. The Stage 1 database is incompatible and stays separate.

```powershell
py -3 -m unittest discover -s tests -v
py -3 -m src.mykyta.observatory --cuts 100 --seed 17 --db runs/sample.sqlite
py -3 -m src.mykyta.observatory --cuts 0 --db runs/sample.sqlite
py -3 -m src.mykyta.contrast runs/sample.sqlite
```

The first headless command creates or resumes a world. The next verifies replay. The last recomputes each admitted action from its paid pre-action state and compares it with waiting in a separate in-memory copy. It reports immediate stock, health, scans, collection and pending differences. Only the evaluator sees these private comparisons. Immediate effects cannot establish long-term benefit.

## Registered mechanics

A 5 by 5 grid has eight seeded sources with capacity two. Each replenishes one unit on a staggered nine-cut clock. A funded observation and decision cost one. An adjacent move costs one and wears the drive. Optical health declines every second cut. Weather cycles every four cuts. Low optics or interference inverts the local availability signal. A shared warning can indicate wear or interference. A one-unit sample reports availability and whether health was low at sampling time. A stale reading can outlive a change in the world. Service costs four and restores both components before autonomous wear. Collection costs two even on a miss. Success removes one unit and creates a twelve-unit settlement two cuts later. There is no automatic rescue.

The scripted policy sees local exits, current cell, noisy signal, warning, paid reading, stock and experience records. It pays for scans, services low health and scores routes using visits, recency and previous successful collection. Trial counts are action-conditioned evidence. They cannot establish the cause of a hidden fault. The policy and its thresholds are supplied by the designer. No weights or update rules are trained. The default board summarizes experience. The simulator toggle, component bars and event journal are observer information.

## Scope and controls

The store uses Stage 1 transaction boundaries, with a separate typed world config and deterministic regeneration. Use the same Python version for replay. The local client is trusted. The HTTP read endpoint exposes private state to local observers. It must never be supplied to the policy. The subprocess is not a hostile-code sandbox. Simulated prices do not meter physical hardware. Full-history replay, backups and long-term disk use need qualification. No official lineage is created.

The diagnostic test runs 100 cuts or until depletion for seeds 17, 23 and 41. The masked driver loses collection records but retains visit counts and identical opportunity rules. Additional exploratory controls disable short-term suppression, route bonus or both while retaining the ability to collect at a previously successful location. These controls were added after viewing the first results. Same initial layouts do not guarantee identical later states. Treat the comparisons as engineering diagnostics only.

First Windows run, stock after 100 cuts, full versus masked: 113 vs 190, 123 vs 166, 124 vs 204 in seed order. Keep these observations with the tested policy. Do not interpret them as evidence against memory in general.

### Exploratory follow-up

Closing stock after 100 cuts, all other default parameters unchanged.

| Seed | Full | Collection records masked | Cooldown off | Return bonus off | Past hits only |
|---|---:|---:|---:|---:|---:|
| 17 | 113 | 190 | 43 | 57 | 46 |
| 23 | 123 | 166 | 37 | 79 | 37 |
| 41 | 124 | 204 | 84 | 91 | 51 |

Both omissions degraded the full policy. Masking all collection records improved it on these layouts. One plausible explanation is that suppressing recent collections discourages a second harvest at a source that still has a unit. The controls above do not isolate this mechanism. Test it prospectively on fresh layouts with differing source capacities. Visit memory remains in all arms. Closing stock excludes pending receipts.
