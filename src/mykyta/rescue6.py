"""External diagnostic only. Never installed as the canonical policy."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
import json
from . import causal, selfmodel
from .track import Track


def rescue(p):
    plan = causal.plan(p)
    b = causal.propose(p,plan)
    if p["leak"] and not plan["choice"] and p["observation"]["stock"] >= 4:
        for k in plan["roles"]:
            if p["health"][k] == 0 and not sum(p["self_model"]["counts"][k]):
                return b | dict(action="service/"+k)
    return b


def run(seed, live, external):
    m = selfmodel.Config(seed=seed, live=live, fee=3, stock=100)
    with TemporaryDirectory() as d:
        path = Path(d)/"rescue.sqlite"
        with Track.create(path,m) as db:
            if external:
                db.driver = rescue
            db.run(1500)
        with Track(path) as db:
            if external:
                db.driver = rescue
            end = db.run(1500)
        with Track(path,audit=True,readonly=True) as db:
            if db.snapshot() != end:
                raise ValueError("Replay mismatch")
            _,s,chain = end
            return dict(seed=seed, live=live, intervention=external,
                        divergent=s["guard"]["external"], cut=s["cut"], stock=s["stock"],
                        packets=s["network"]["packets"], loss=s["plant"]["loss"],
                        repairs=s["plant"]["attempts"], counts=s["self_model"]["counts"],
                        digest=chain)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    seeds = list(range(611,617))
    parser.add_argument("--seed", type=int, choices=seeds)
    arg = parser.parse_args().seed
    for seed in ([arg] if arg else seeds):
        for live in (True,False):
            for ext in (False,True):
                print(json.dumps(run(seed,live,ext),sort_keys=True),flush=True)
