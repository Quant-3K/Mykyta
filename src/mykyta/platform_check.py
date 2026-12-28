"""Repeatable timing and durability checks on disposable files."""
from pathlib import Path
import tempfile
import time
from .track import Track
from .boundary import Config


def main():
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder) / "run.sqlite"
        with Track.create(path, Config()) as t:
            start = time.monotonic()
            seq,s,chain = t.run(10000)
            print("BENCH45", s["cut"], seq, s["phase"], s["stock"], path.stat().st_size,
                  round(time.monotonic()-start,3), chain, flush=True)
        for full in (False, True):
            start = time.monotonic()
            with Track(path, audit=full, readonly=True) as t:
                if t.snapshot() != (seq,s,chain):
                    raise RuntimeError("Restart divergence")
                print("REOPEN45", full, round(time.monotonic()-start,3),
                      t.db.execute("SELECT COUNT(*) FROM points").fetchone()[0], flush=True)


if __name__ == "__main__":
    main()
