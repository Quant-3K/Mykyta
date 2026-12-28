# Stage 1 · BENCH-001

## What the run demonstrates

One trusted scripted driver offers delivery on even cuts and waits on odd cuts. It receives only run, cut, stock after sensing, public job alias and signal. The CLI passes these via JSON to a separate Python process in a temporary working directory. Python isolated mode limits imports. The process still has the user's OS rights. Only run trusted code. The driver has no learning mechanism.

Each open cycle costs one modeled unit. A successful delivery reserves three additional units and spends them once on execution. Each accepted job produces one simulator receipt worth seven units, credited at opening two cuts later. Private sensor and beacon faults produce the same signal in this version. The driver ignores the signal. These are chosen engineering fixtures.

| Completed cut (zero-based) | Action | Stock at close | Receipts paid so far |
|---|---|---:|---:|
| 0 | deliver | 8 | 0 |
| 1 | wait | 7 | 0 |
| 2 | deliver | 10 | 1 |
| 3 | wait | 9 | 1 |
| 4 | deliver | 12 | 2 |
| 5 | wait | 11 | 2 |

The console shows the next cut number after each effect. A fresh six-cut run ends with three deliveries and one receipt pending. At opening 6 it pays out, then sensing costs one unit. Repeating START continues that history. To check replay without another step use --cuts 0 on an existing file. A missing file initializes a fresh bench.

## State and failure boundaries

The SQLite database stores manifest, expected journal head and complete state at each boundary. The issuer uses BEGIN IMMEDIATE, checks the requested sequence, validates terms and serializes reservations. Only the public proposal fields can be submitted. Malformed or stale submissions leave the current decision open for retry. Valid but disallowed proposals move through a refusal to idle drift. If stock reaches zero with outstanding receipts, autonomous cuts continue until a receipt arrives. Without receipts the bench terminates.

A process killed before commit leaves the preceding boundary. After commit the next invocation resumes the next phase. Startup recomputes events from the manifest, checks the chain and matches the latest head. This detects accidental divergence including a missing final row. An actor able to rewrite the entire database or replace it with an old valid copy is outside this protection. Use a single local disk. Close the program before copying the database. The schema is for fresh Stage 1 files only.

## Evidence and limits

- UO U1–U3 — deterministic state and replay, paired private causes and public transcript checks. No general successor-coverage proof.
- U4–U8 — bound simulated effects, serialized claims, duplicate rejection, delayed accounting and competing writers. No external gateway, organization migration or full QTStoic implementation.
- U9–U12 — monotone refusal count and pay-first budgets. Certified incident repair, authorized self-modification and learned policy isolation remain open.
- Independent accounting check enumerates 8 opening balances, 3 delays and 81 four-cut programs for 1,944 combinations. Fees and payments stay fixed. This checks the finite resource rules only.
- Test suite includes process termination inside the effect transaction, reopening at all 18 boundaries, forged fields, journal corruption and CLI continuation. Reproduce from the root with python -m unittest discover -s tests -v.

Current storage and startup work grow with history. No laptop benchmark, long-duration qualification, full combined ecology, independently developed self-boundaries or official genesis is claimed. No external services receive commands.
