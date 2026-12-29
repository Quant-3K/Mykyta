# Mykyta

**Quant-Trika · Digital Organism Research and Engineering**

Mykyta is a local-first research project studying whether a persistent digital organism can discover its own functional dependencies and maintain them under resource constraints.

**Status** — [Stage 7.5 · Fundamental QT conformance audit](docs/STAGE-7.5.md). Independent profiles 1–7, 46, 55 and 65. Research bench only. No official genesis.

## Start here

For **Stage 7.5**, extract the archive and run **AUDIT75.bat** with Python 3.11+ on Windows. It checks stored evidence and integrity only. The [audit](docs/STAGE-7.5.md) explains the mixed result against matched controls and full replication. Stage 7 remains experimental.

For **Stage 7**, extract into a writable folder and double-click **STAGE7.bat** with Python 3.11+ on Windows. Press “Запустити”. The first comparison appears after 513 steps. Close the server before **AUDIT7.bat**. The [study and controls](docs/STAGE-7.md) include a faster command-line route. No previous history is upgraded.

For **Stage 6.6**, run **AUDIT66.bat** on Windows with Python 3.11+ to check the published evidence and display the comparison. The [audit report](docs/STAGE-6.6.md) includes instructions for a fresh offline replication. This release keeps the existing controllers and histories intact. STAGE65.bat still launches the organism.

For **Stage 6.5**, extract to a writable folder and open **STAGE65.bat** with Python 3.11+ on Windows. Press “Запустити”. Watch the first trial at cut 47 on the default run. Stop the console before **AUDIT65.bat**. [Results, failure analysis and controls](docs/STAGE-6.5.md).

For **Stage 6**, extract to a writable folder. Open **STAGE6.bat** on Windows with Python 3.11+ and press “Запустити”. Close the console before **AUDIT6.bat**. This uses a new runs/stage6.sqlite history. The [results and limitations](docs/STAGE-6.md) distinguish the autonomous policy from a separate external rescue experiment.

For **Stage 5.5**, extract to a writable directory and open **STAGE55.bat** with Python 3.11+ on Windows. Press “Запустити”. The board separates possible roles, current diagnostic evidence and the last repair attribution. Close the server before running **AUDIT55.bat**. See the [contract, negative results and offline controls](docs/STAGE-5.5.md). No historical database is upgraded.

For **Stage 5**, extract the ZIP and double-click **STAGE5.bat** on Windows with Python 3.11+. Press “Запустити” and observe the inferred channel. Close the server before **AUDIT5.bat**. See [instructions and results](docs/STAGE-5.md) and the [frozen protocol](docs/STAGE-5-PROTOCOL.md). Earlier databases remain separate.

For Stage 4.6 extract the ZIP and double-click **STAGE46.bat** on Windows with Python 3.11+. This opens runs/stage46.sqlite. Use **AUDIT46.bat** after closing the server to replay that history. The [contract and results](docs/STAGE-4.6.md) explain the limits of the displayed coverage.

For the [Stage 4.5 baseline](docs/STAGE-4.5.md), double-click **MYKYTA.bat**. The default is the Stage 4 bench on a new compact history at runs/integrated.sqlite. Pause the Observatory and press Ctrl+C in the console before using command-line tools. Double-click **AUDIT.bat** to verify its entire history. **TEST.bat** runs offline tests. No external packages or GPU required.

```powershell
py -3 -m src.mykyta.platform new runs/long.sqlite --profile 4 --seed 201
py -3 -m src.mykyta.platform run runs/long.sqlite --cuts 10000
py -3 -m src.mykyta.platform audit runs/long.sqlite
py -3 -m src.mykyta.platform open runs/long.sqlite
```

**Research rule** — Check individual mechanisms for correctness. Study the organism as a whole. Evaluate development from its life history.

Previously created databases remain separate. [Import and recovery instructions](docs/STAGE-4.5.md) · [Stage 4 functional boundaries](docs/STAGE-4.md)

## Open Stage 4

Extract the ZIP. With Python 3.11+ and the Windows Python launcher installed, double-click **STAGE4.bat**. Select **Запустити**. The default route changes at cut 90. Watch the channel table through cut 130. **Показати ролі симулятора** reveals observer information only. Pause before stopping the console with Ctrl+C. Reopen to resume runs/boundary.sqlite.

[Study protocol](docs/STAGE-4-PROTOCOL.md) · [Stage 3 forecasts](docs/STAGE-3.md)

```powershell
py -3 -m src.mykyta.stage4 --db runs/new4.sqlite --seed 205 --port 0
py -3 -m src.mykyta.boundary_study
```

## Open the Stage 3 Observatory

Extract the ZIP and double-click **STAGE3.bat** with Python 3.11+ and the Windows Python launcher installed. Use **Один крок** or **Запустити**. To stop, pause and press Ctrl+C in the console. The new bench uses runs/reflect.sqlite. Reopening continues the same history. A fresh database is needed for different parameters.

[Protocol fixed before the first evaluation](docs/STAGE-3-PROTOCOL.md) · [Earlier Stage 2 world](docs/STAGE-2.md)

```powershell
py -3 -m src.mykyta.stage3 --db runs/worldA.sqlite --capacity 1 --seed 41 --port 0
py -3 -m src.mykyta.panel_study
```

## Open the Stage 2 world

Extract the ZIP. On Windows with Python 3.11+ and the Python launcher, double-click **STAGE2.bat**. The default browser opens a paused local Observatory on 127.0.0.1. Keep the console open. Click **Один крок** for one cut or **Запустити** for continuous operation. Pause before closing. Press Ctrl+C in the console to stop. A repeat launch resumes runs/world.sqlite. Use a fresh filename to start a different world.

```powershell
py -3 -m src.mykyta.observatory --db runs/second.sqlite --seed 23 --port 0
```

The original [Stage 1 integration bench](docs/STAGE-1.md) remains separate.

## Run the Stage 1 bench on Windows

Extract the project ZIP. With Python 3.11+ and the Windows Python launcher installed, double-click **TEST.bat** to run the tests or **START.bat** for six simulated cuts. Each subsequent start continues the same local history. No API key, package downloads or GPU required.

From PowerShell inside the extracted project:

```powershell
py -3 -m src.mykyta --db runs/demo.sqlite --cuts 6
py -3 -m src.mykyta --db runs/demo.sqlite --cuts 0
```

Use a new database filename for an independent run. Keep the database private.

## Start here

For **Stage 7.5**, extract the archive and run **AUDIT75.bat** with Python 3.11+ on Windows. It checks stored evidence and integrity only. The [audit](docs/STAGE-7.5.md) explains the mixed result against matched controls and full replication. Stage 7 remains experimental.

For **Stage 6.6**, run **AUDIT66.bat** on Windows with Python 3.11+ to check the published evidence and display the comparison. The [audit report](docs/STAGE-6.6.md) includes instructions for a fresh offline replication. This release keeps the existing controllers and histories intact. STAGE65.bat still launches the organism.

For **Stage 6.5**, extract to a writable folder and open **STAGE65.bat** with Python 3.11+ on Windows. Press “Запустити”. Watch the first trial at cut 47 on the default run. Stop the console before **AUDIT65.bat**. [Results, failure analysis and controls](docs/STAGE-6.5.md).

For **Stage 6**, extract to a writable folder. Open **STAGE6.bat** on Windows with Python 3.11+ and press “Запустити”. Close the console before **AUDIT6.bat**. This uses a new runs/stage6.sqlite history. The [results and limitations](docs/STAGE-6.md) distinguish the autonomous policy from a separate external rescue experiment.

For **Stage 5.5**, extract to a writable directory and open **STAGE55.bat** with Python 3.11+ on Windows. Press “Запустити”. The board separates possible roles, current diagnostic evidence and the last repair attribution. Close the server before running **AUDIT55.bat**. See the [contract, negative results and offline controls](docs/STAGE-5.5.md). No historical database is upgraded.

For **Stage 5**, extract the ZIP and double-click **STAGE5.bat** on Windows with Python 3.11+. Press “Запустити” and observe the inferred channel. Close the server before **AUDIT5.bat**. See [instructions and results](docs/STAGE-5.md) and the [frozen protocol](docs/STAGE-5-PROTOCOL.md). Earlier databases remain separate.

- [Research objective](docs/MYKYTA-VISION.md) and [genesis criteria](docs/GENESIS.md)
- [Architecture](docs/ARCHITECTURE.md) and [combined world](docs/WORLD.md)
- [Governance](docs/GOVERNANCE.md), [composition](docs/COMPOSITION.md) and [self-discovery](docs/SELF-DISCOVERY.md)
- [Source mapping](docs/MATHEMATICAL-TRACEABILITY.md) and [verification](docs/VERIFICATION.md)
- [Stage 1 backlog](docs/DEVELOPMENT.md) and [contributor instructions](AGENTS.md)

The documents in this repository are a working edition reconstructed from the Stage 0 discussion. The original 18-file handoff remains separate. See [archive verification](docs/ARCHIVE.md) for the distinction. No source corpus, private runtime state or credentials belong in this repository.

## Development

Target Windows 11 x64, CPU first, 16 GB RAM. Use Python 3.11 or newer. Run from the project root.

```powershell
py -3 -m unittest discover -s tests -v
```

Tests cover repository integrity, accounting, public observations and transaction recovery. Use bench identities until the genesis review.
