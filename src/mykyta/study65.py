"""Matched whole histories. No private observations cross into the planner."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from . import contingent, selfmodel, uncertainty, rescue6
from .study55 import Observer
from .track import Track


def run(m,n,external=False):
    stats = dict(targeted=0,necessary=0,not_necessary=0,no_recovery=0,unresolved=0)
    with TemporaryDirectory() as folder:
        path = Path(folder)/"life.sqlite"
        for part in (0,1):
            with (Observer(path) if part else Observer.create(path,m)) as db:
                db.stats = stats
                if external:
                    db.driver = rescue6.rescue
                if part:
                    db.last_role,db.ordinary_leak = prior
                end = db.run(n//2)
                prior = (getattr(db,"last_role",None),getattr(db,"ordinary_leak",None))
        with Track(path,readonly=True,audit=True) as db:
            if db.snapshot()!=end:
                raise ValueError("Durability mismatch")
        seq,s,chain = end
        ext = s["guard"]["external"]
        if (ext and not external) or s["stock"]+s["spent"]!=m.stock+s["earned"]+s["network"]["paid"]:
            raise ValueError("Unexpected intervention or balance")
        x = s.get("exploration",{})
        return dict(**stats,seed=m.seed,start=m.stock,live=m.live,price=1+m.fee,
                    profile=m.schema,arm="rescue" if external else m.rule,external=ext,
                    horizon=n,cut=s["cut"],seq=seq,phase=s["phase"],digest=chain,
                    stock=s["stock"],spent=s["spent"],earned=s["earned"],paid=s["network"]["paid"],
                    loss=s["plant"]["loss"],packets=s["network"]["packets"],tests=s["risk"]["tests"],
                    proposed=x.get("proposed"),admitted=x.get("admitted"),distinct=x.get("distinct"),
                    counts=s.get("self_model",{}).get("counts"))


def panel(seed):
    if seed==201:
        yield run(contingent.Config(seed=seed),10000)
        return
    for stock in (100,20):
        p = dict(seed=seed,stock=stock,fee=3)
        yield run(selfmodel.Config(**p),3000)
        yield run(contingent.Config(**p,rule="fixed"),3000)
        yield run(contingent.Config(**p),3000)
        yield run(uncertainty.Config(**p,rule="passive"),3000)
        yield run(selfmodel.Config(**p),3000,True)
    for fee,live in ((0,True),(3,False)):
        for engine in (selfmodel,contingent):
            yield run(engine.Config(seed=seed,fee=fee,live=live,stock=100),3000)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    seeds = [201,*range(651,657)]
    parser.add_argument("--seed",type=int,choices=seeds)
    arg = parser.parse_args().seed
    for seed in ([arg] if arg else seeds):
        for item in panel(seed):
            print(json.dumps(item,sort_keys=True),flush=True)
