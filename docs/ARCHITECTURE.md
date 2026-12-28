# One history with separate powers

Proposed local stack — Python CPU workers, serialized SQLite authority, isolated learner, simulator, evaluator and read-only Observatory. No live external actuators.

| Owner | Private state | Permitted output |
|---|---|---|
| Simulator | hidden wear, world, queues, clocks and random streams | sensor projections and private receipts |
| Authority | caps, certificates, incident history, claims and obligations | bound decision |
| Learner | public history, methods, forecasts and beliefs | proposal and prediction |
| Evaluator | hidden causes, interventions, holdouts | report after sealing |

## Order of a simulated cut

1. Reconcile prior receipts and freeze opening stock, cut and versions.
2. Pay bounded sensing and computation. Release only available observations.
3. Seal predictions. Check exact proposal against current authority and phase coverage.
4. Atomically reserve worst-case exposure and issue a unique claim.
5. Consume once, record phases and advance independent world events even on refusal.
6. Settle on evidence. Credit verified earnings at the next opening. Persist queues, RNG streams, books, state, versions and log position.

Every record carries schema, run, branch, cut, sequence and provenance. Keep secret digests off public projections. Use integer resource quanta. Never retry an ambiguous effect blindly. A pause freezes the full simulation clock. Restoring an earlier state creates a separate branch.
