# Stage 1 integration bench

Status — steps 1–4 implemented for the [scripted bench](STAGE-1.md). Step 5 has a bounded accounting oracle. Target hardware qualification is pending. No official genesis.

1. Define typed manifests, private and public records, event ordering and versioned integer resource units.
2. Implement independent simulation, the proposal interface and a serialized authority. Require payment before effects and preserve unresolved claims.
3. Connect one paid delivery to delayed settlement. Refusal must still advance autonomous world events.
4. Restore from every transaction boundary. Compare semantic hashes and reject duplicates, altered actions and leaked hidden data.
5. Compare exact and optimized decisions on a registered domain. Record missing coverage.
6. Test Windows 11 x64 offline startup, peak RAM, log growth, backup and restore. Initial measurement target is four worker threads and 6 GiB total working set.

The first pull request should contain steps 1–4 with a labelled bench driver, offline command, negative tests and reproduction evidence. Track later work separately. No automatic genesis after a green test run.
