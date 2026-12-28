# Mykyta

**Quant-Trika · Digital Organism Research and Engineering**

Mykyta is a local-first research project studying whether a persistent digital organism can discover its own functional dependencies and maintain them under resource constraints.

**Status** — Stage 0 engineering handoff. Stage 1 integration bench planned. No runnable organism or official genesis yet.

## Start here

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

These checks cover repository integrity only. No runtime dependencies or installation steps are required yet. Use bench identities until the genesis review.
