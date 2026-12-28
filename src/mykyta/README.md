# Bench implementation

- model.py defines the pure rules for a supplied state, records and observations.
- store.py serializes the event log and checkpoint with a single SQLite transaction per boundary.
- driver.py is a trusted scripted producer with a JSON interface.
- __main__.py runs or verifies a persistent local database.

Run from the repository root using python -m src.mykyta. See [Stage 1](../../docs/STAGE-1.md).
