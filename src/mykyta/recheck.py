"""Reproduce the integrated Stage 4.6 panel. Disposable histories only."""
import json
from pathlib import Path
import tempfile
from .track import Track
from .conformance import Config
from .boundary import Config as Baseline


def run(path, m, n):
    with Track.create(path, m) as t:
        t.run(n // 2)
    with Track(path) as t:
        expected = t.run(n - n // 2)
    with Track(path, audit=True, readonly=True) as t:
        seq, s, chain = t.snapshot()
        if (seq, s, chain) != expected or s["stock"] + s["spent"] != (
                m.stock + s["earned"] + s["network"]["paid"]):
            raise RuntimeError("History or accounting divergence")
        results = dict(profile=m.schema, seed=m.seed, start=m.stock, requested=n,
                       steps=seq, cut=s["cut"], phase=s["phase"], stock=s["stock"],
                       spent=s["spent"], earned=s["earned"], paid=s["network"]["paid"],
                       packets=s["network"]["packets"], incidents=s["incidents"],
                       meter=s.get("meter"), guard=s.get("guard"), digest=chain)
        print(json.dumps(results, sort_keys=True), flush=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        panel = [(Config(seed=201), 100000)]
        for seed in (301, 302, 303):
            for stock in (100, 20):
                for cls in (Baseline, Config):
                    panel.append((cls(seed=seed, stock=stock), 10000))
        for j, (m, n) in enumerate(panel):
            run(Path(folder) / str(j), m, n)
