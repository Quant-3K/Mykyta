# Stage 4.5 · Integration and engineering audit

## Research contract

Check individual mechanisms for correctness. Study the organism as a whole. Evaluate development from its life history. These engineering runs test software continuity only. Preserve the earlier ablations and negative observations. No new capability or official birth is claimed.

## Audit and decisions

| Finding | Change or disposition |
|---|---|
| Four branches are a single ancestor chain | Build on Stage 4, retain historical entry points and use the same transition functions |
| Legacy store wrote every complete state and replayed all rows on open | New format 45 stores commands, outcomes and per-transition digests, complete snapshots every 128 completed cuts, and one replaceable committed head |
| Stage-specific manifests represent different experiments | Pin profile and parameters per file. Import each separately. Never concatenate histories or automatically promote an earlier organism to another profile |
| Observatory originally relied on full journal snapshots | Reconstruct recent history from a checkpoint and replay. Interactive proposals still use the trusted child process |
| Process creation and disk commits dominated long loops | Headless execution calls the same fixed drivers in process, in batches of 32 cuts by default. Only simulated local effects are supported |
| Silent corruption or interruption during migration | Read the source in a read-only transaction, rebuild in a new file, compare every historical state, event and digest, reject incomplete or mismatched histories |
| Early probes were sometimes more expensive than direct rules | Retain Stage 3/4 controls. The cost model, learning policy, simulator, and eligibility criteria stay unchanged |

## Commands

Close other writers first. Run from the extracted project directory. Use unique paths and local storage. No database is included. All paths below are examples. Profile 1 is headless. Profiles 2–4 also support the Observatory. The default profile is 4.

```powershell
py -3 -m src.mykyta.platform new runs/research.sqlite --profile 4 --seed 205
py -3 -m src.mykyta.platform run runs/research.sqlite --cuts 10000 --batch 32
py -3 -m src.mykyta.platform show runs/research.sqlite
py -3 -m src.mykyta.platform audit runs/research.sqlite
py -3 -m src.mykyta.platform backup runs/research.sqlite --to backups/research-01.sqlite
py -3 -m src.mykyta.platform restore backups/research-01.sqlite --to runs/recovered.sqlite
py -3 -m src.mykyta.platform open runs/recovered.sqlite
```

A run requests additional cuts and stops early on terminal depletion. The current screen is not a forecast of future viability. A fresh open creates a new history if the path is absent. Use show or audit to require an existing file. Batch size 1–128 controls the maximum pending work in headless mode. A killed process loses the in-flight batch and resumes from the last committed head. For an interactive cut each phase commits independently. Storage still grows linearly with transitions. A full audit remains linear. Quick startup verifies the checkpoint seal and tail only. Older damage can remain undiscovered until a full audit. Local hashes are not authentication against rewriting or substitution. Maintain independent trusted copies. Restore creates a separate file with identical ancestry. Never count a resumed copy as independent evidence.

### Earlier local databases

```powershell
py -3 -m src.mykyta.platform import runs/boundary.sqlite --to runs/imported.sqlite
py -3 -m src.mykyta.platform audit runs/imported.sqlite
py -3 -m src.mykyta.platform open runs/imported.sqlite
```

Legacy file defaults are bench.sqlite, world.sqlite, reflect.sqlite and boundary.sqlite under runs. Use the actual original path. The launcher never auto-imports, overwrites an import target or deletes the source. Preserve the source on failure. A terminated import can leave an incomplete destination. Retry to a new path. Legacy tools such as Stage 2 contrast still expect their original database format.

## Qualification

Use python -m unittest discover -s tests -v and python -m src.mykyta.platform_check. The latter uses disposable Windows-compatible files. BYTES45 compares sizes after the first 256 cuts. BENCH45 reports actual cut, transition count, phase, stock, bytes, seconds for the additional 9,744 requested cuts, and digest. REOPEN45 reports audit flag, elapsed seconds and checkpoint count including origin. Host timing is indicative only. Tests compare all profiles, interrupted transactions and a prepared claim across conversion. Continue to price host overhead separately, test longer horizons and validate the target laptop before any release claim.
