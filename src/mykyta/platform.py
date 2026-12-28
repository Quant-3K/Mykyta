"""Single launcher for existing Mykyta profiles and long-history operations."""
import argparse
import json
from pathlib import Path
import time
import sqlite3
import sys

from .track import PROFILES, Track, backup, convert
from .observatory import launch


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("new","run","show","audit","backup","restore","import","open"))
    parser.add_argument("db", type=Path, nargs="?", default=Path("runs/integrated.sqlite"))
    parser.add_argument("--to", type=Path)
    parser.add_argument("--profile", type=int, choices=PROFILES)
    parser.add_argument("--seed", type=int)
    parser.add_argument("--cuts", type=int, default=100)
    parser.add_argument("--batch", type=int, default=32)
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--stock", type=int)
    parser.add_argument("--require-policy", action="store_true")
    parser.add_argument("--rule", choices=("adaptive", "frozen", "direct", "blanket", "active", "passive", "value", "fixed", "contingent", "reflective", "shadow"))
    parser.add_argument("--sham", action="store_true")
    parser.add_argument("--stable-role", action="store_true")
    parser.add_argument("--fee", type=int, choices=(0, 3))
    args = parser.parse_args()
    if args.fee is not None and (args.action != "new" or args.profile not in (55, 6, 65, 7)):
        parser.error("--fee requires new --profile 55 or 6 or 65 or 7")
    if (args.rule or args.sham or args.stable_role) and (args.action != "new" or args.profile not in (5, 55, 6, 65, 7)):
        parser.error("Use new --profile 5 or 55 or 6 or 65 or 7")
    if args.require_policy and args.action != "audit":
        parser.error("--require-policy is for full audit")
    if args.stock is not None and (args.action != "new" or args.profile not in (5, 46, 55, 6, 65, 7)):
        parser.error("Use --stock with new --profile 5, 46 or 55 or 6 or 65 or 7")
    start = time.monotonic()
    if args.action != "new" and not args.db.is_file() and args.action != "open":
        parser.error(f"Missing history: {args.db}. Start MYKYTA.bat first or specify an existing database.")
    if not 0 <= args.port <= 65535:
        parser.error("Invalid port")
    if args.action in ("restore", "import", "backup") and (args.profile or args.seed is not None):
        parser.error("Copy operations preserve the source profile and seed")
    if args.action in ("restore", "import", "backup"):
        if not args.to:
            parser.error("Specify a new destination with --to")
        (convert if args.action == "import" else backup)(args.db, args.to)
        print("Verified", args.to)
        return
    create = args.action == "new" or (args.action == "open" and not args.db.exists())
    if create:
        if args.action == "open" and args.profile == 1:
            parser.error("Profile 1 is headless. Use new then run.")
        params = {} if args.stock is None else {"stock": args.stock}
        if args.profile == 7:
            params.update(rule=args.rule or "reflective", fee=3 if args.fee is None else args.fee,
                          live=not args.sham, rewire=not args.stable_role)
        if args.profile == 65:
            params.update(rule=args.rule or "contingent", fee=3 if args.fee is None else args.fee,
                          live=not args.sham, rewire=not args.stable_role)
        if args.profile in (55, 6):
            params.update(rule=args.rule or ("value" if args.profile == 6 else "active"), fee=args.fee or 0, live=not args.sham,
                          rewire=not args.stable_role)
        if args.profile == 5:
            params.update(rule=args.rule or "adaptive", live=not args.sham, rewire=not args.stable_role)
        if args.seed is not None:
            if args.profile == 1:
                parser.error("No seed in profile 1")
            params["seed"] = args.seed
        track = Track.create(args.db, PROFILES[args.profile or 4][0].config_type(**params))
    else:
        if args.seed is not None:
            parser.error("Seed only applies to new histories")
        track = Track(args.db, audit=args.action=="audit", readonly=args.action in ("audit","show"))
    with track as t:
        if args.profile and args.profile != t.m.schema:
            parser.error(f"History uses profile {t.m.schema}, requested {args.profile}. Choose a different path.")
        if args.action == "open":
            if t.m.schema == 1:
                parser.error("Profile 1 is headless. Use run or show.")
            launch(t, args.port)
            return
        if args.action == "run":
            t.run(args.cuts, args.batch)
        seq,s,chain = t.snapshot()
        details = {}
        if t.m.schema in (5, 46, 55, 6, 65, 7):
            details.update(guard=s["guard"], meter=s["meter"], revision=t.m.revision)
        if t.m.schema == 7:
            details.update(strategy=s["strategy"])
        if t.m.schema == 65:
            details.update(exploration=s["exploration"])
        if t.m.schema in (6, 65, 7):
            details.update(self_model=s["self_model"])
        if t.m.schema in (55, 6, 65, 7):
            details.update(rule=t.m.rule, live=t.m.live, fee=t.m.fee, rewire=t.m.rewire,
                           inference=s["inference"], risk=s["risk"], loss=s["plant"]["loss"])
        if t.m.schema == 5:
            details.update(rule=t.m.rule, live=t.m.live, rewire=t.m.rewire,
                           plant={k: v for k, v in s["plant"].items() if k not in ("order", "switches")})
        if args.require_policy:
            if t.m.schema not in (5, 46, 55, 6, 65, 7):
                parser.error("Policy comparison requires profile 5, 46 or 55 or 6 or 65 or 7")
            if s["guard"]["external"]:
                parser.error("History contains divergent proposals")
        print(json.dumps(dict(**details, profile=t.m.schema, run=t.m.run, seq=seq, cut=s["cut"],
            phase=s["phase"],stock=s["stock"],spent=s["spent"],digest=chain,
            checkpoints=t.db.execute("SELECT COUNT(*) FROM points").fetchone()[0],
            bytes=args.db.stat().st_size,seconds=round(time.monotonic()-start,3),
            verification="full" if args.action=="audit" else "checkpoint and tail")))


if __name__ == "__main__":
    try:
        main()
    except (OSError, sqlite3.Error, ValueError, TypeError, KeyError, RuntimeError) as exc:
        sys.exit(f"Mykyta stopped: {exc}")
