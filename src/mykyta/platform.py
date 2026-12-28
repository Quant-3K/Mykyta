"""Single launcher for existing Mykyta profiles and long-history operations."""
import argparse
import json
from pathlib import Path
import time
import webbrowser

from .track import PROFILES, Track, backup, convert
from .observatory import serve


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("new","run","show","audit","backup","restore","import","open"))
    parser.add_argument("db", type=Path, nargs="?", default=Path("runs/integrated.sqlite"))
    parser.add_argument("--to", type=Path)
    parser.add_argument("--profile", type=int, choices=PROFILES, default=4)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--cuts", type=int, default=100)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--port", type=int, default=0)
    args = parser.parse_args()
    start = time.monotonic()
    if args.action in ("restore", "import", "backup"):
        if not args.to:
            parser.error("Specify a new destination with --to")
        (convert if args.action == "import" else backup)(args.db, args.to)
        print("Verified", args.to)
        return
    create = args.action == "new" or (args.action == "open" and not args.db.exists())
    if create:
        params = {}
        if args.seed is not None:
            if args.profile == 1:
                parser.error("No seed in profile 1")
            params["seed"] = args.seed
        track = Track.create(args.db, PROFILES[args.profile][0].config_type(**params))
    else:
        if args.seed is not None:
            parser.error("Seed only applies to new histories")
        track = Track(args.db, audit=args.action=="audit", readonly=args.action in ("audit","show"))
    with track as t:
        if args.action == "open":
            if t.m.schema == 1:
                parser.error("Profile 1 is headless. Use run or show.")
            with serve(t, args.port) as http:
                url = f"http://{http.host}/#{http.token}"
                print("Mykyta Observatory", url, flush=True)
                webbrowser.open(url)
                try:
                    http.serve_forever()
                except KeyboardInterrupt:
                    pass
            return
        if args.action == "run":
            t.run(args.cuts, args.batch)
        seq,s,chain = t.snapshot()
        print(json.dumps(dict(profile=t.m.schema, run=t.m.run, seq=seq, cut=s["cut"],
            phase=s["phase"],stock=s["stock"],spent=s["spent"],digest=chain,
            checkpoints=t.db.execute("SELECT COUNT(*) FROM points").fetchone()[0],
            bytes=args.db.stat().st_size,seconds=round(time.monotonic()-start,3),
            verification="full" if args.action=="audit" else "checkpoint and tail")))


if __name__ == "__main__":
    main()
