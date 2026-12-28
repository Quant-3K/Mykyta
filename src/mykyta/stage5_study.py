"""Observer-only protocol runner. One Track per history, no observer feedback."""
from dataclasses import replace
import argparse
import json
from pathlib import Path
import tempfile

from .maintenance import Config
from .track import Track


def score(t, horizon):
    seq, s, chain = t.snapshot()
    m, p = t.m, s["plant"]
    changes = p["switches"] if m.rewire else []
    start = changes[0] if changes else 0
    windows = [dict(start=x, end=y, identified=None, preventive=None)
               for x, y in zip(changes, changes[1:] + [horizon])]
    packets = post = cut = 0
    old = t.engine.origin(m)
    for raw, stored in t.db.execute("SELECT cmd,event FROM events ORDER BY seq"):
        cmd, e = json.loads(raw), json.loads(stored)
        t.engine.transition(m, old, cmd)
        if cmd["op"] == "apply":
            if cut >= start:
                post += e["packets"] - packets
            packets = e["packets"]
        for idx, w in enumerate(windows):
            if w["start"] <= cut < w["end"]:
                role = p["order"][idx+1]
                model = old["plant"]["experience"]
                test = model["last_test"]
                if (cmd["op"] == "open" and w["identified"] is None and model["role"] == role
                        and test and test["supported"] and test["cut"] == cut and cut > w["start"]):
                    w["identified"] = cut
                if (cmd["op"] == "apply" and w["identified"] is not None
                        and w["preventive"] is None and e["action"] == "service/"+role
                        and not old["plant"]["receipt"]["before"] and model["role"] == role):
                    w["preventive"] = cut
        cut = old["cut"]
    if old != s or packets != s["network"]["packets"]:
        raise ValueError("Score replay mismatch")
    return dict(seed=m.seed, rule=m.rule, live=m.live, rewire=m.rewire, horizon=horizon,
                cut=s["cut"], survived=s["cut"] == horizon, seq=seq, digest=chain,
                stock=s["stock"], spent=s["spent"], earned=s["earned"], paid=s["network"]["paid"],
                loss=p["loss"], attempts=p["attempts"], packets=packets, opportunities=(horizon+1)//2,
                post=post, eligible=(horizon+1)//2-(start+1)//2, changes=windows,
                substitutions=s["guard"]["recoveries"], divergent=s["guard"]["external"],
                nominal_uncovered=s["guard"]["uncovered"], conditional=s["meter"]["upkeep"]//50,
                acquired=bool(windows) and s["cut"] == horizon and all(
                    w["identified"] is not None and w["identified"]-w["start"] <= 100
                    and w["preventive"] is not None for w in windows))


def run(m, n):
    with tempfile.TemporaryDirectory() as d:
        path = Path(d)/"research.sqlite"
        with Track.create(path, m) as t:
            t.run(n//2)
        with Track(path) as t:
            expected = t.run(n-n//2)
        with Track(path, audit=True, readonly=True) as t:
            if expected != t.snapshot():
                raise RuntimeError("Restart mismatch")
            return score(t, n)


def panel(seed):
    m = Config(seed=seed)
    if seed == 201:
        yield run(m, 100000)
    else:
        for rule in ("adaptive", "frozen", "direct", "blanket"):
            for live in ((True, False) if rule in ("adaptive", "frozen") else (True,)):
                yield run(replace(m, rule=rule, live=live), 3000)
        yield run(replace(m, rewire=False), 3000)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, choices=[201, *range(501, 507)])
    args = parser.parse_args()
    for seed in ([args.seed] if args.seed else [*range(501, 507), 201]):
        for row in panel(seed):
            print(json.dumps(row, sort_keys=True), flush=True)
