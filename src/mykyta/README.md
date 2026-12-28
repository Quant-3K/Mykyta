# Bench implementation

- model.py defines the pure rules for a supplied state, records and observations.
- store.py serializes the event log and checkpoint with a single SQLite transaction per boundary.
- driver.py is a trusted scripted producer with a JSON interface.
- __main__.py runs or verifies a persistent local database.

Run from the repository root using python -m src.mykyta. See [Stage 1](../../docs/STAGE-1.md).

## Stage 2

world.py uses the same journal with its own schema, transition and observation projection. explorer.py reads only the public JSON in normal execution. observatory.py serves panel.html on loopback and controls the local clock. contrast.py replays paid states for observer-only comparisons. See [Stage 2](../../docs/STAGE-2.md).
