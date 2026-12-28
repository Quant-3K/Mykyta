import argparse
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from .store import Bench


def isolated_driver(view):
    with tempfile.TemporaryDirectory() as directory:
        reply = subprocess.run(
            [sys.executable, "-I", str(Path(__file__).resolve().with_name("driver.py"))],
            input=json.dumps(view), text=True, capture_output=True, check=True,
            timeout=10, cwd=directory,
        )
    return json.loads(reply.stdout)


def main():
    parser = argparse.ArgumentParser(description="Mykyta Stage 1 | BENCH only")
    parser.add_argument("--db", type=Path, default=Path("runs/bench.sqlite"))
    parser.add_argument("--cuts", type=int, default=6, help="additional cuts, 0 verifies only")
    args = parser.parse_args()
    if args.cuts < 0:
        parser.error("cuts must be nonnegative")
    args.db.parent.mkdir(exist_ok=True, parents=True)
    with Bench(args.db) as bench:
        _, state, _ = bench.snapshot()
        end = state["cut"] + args.cuts
        while state["cut"] < end and state["phase"] != "terminal":
            event = bench.step(isolated_driver)
            _, state, _ = bench.snapshot()
            print(f"{state['cut']:4} {event['kind']:14} stock={state['stock']} "
                  f"reserved={state['reserved']} paid={state['paid']}")
        print(bench.m.run, "replay verified", bench.verify())


if __name__ == "__main__":
    main()
