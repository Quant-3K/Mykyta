"""Stage 7 matched histories. Counterfactual continuations never inform a live policy."""
import argparse
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import shutil
from . import reflection7, strategy, contingent, uncertainty
from .study55 import Observer
from .track import Track


def verify(path,end):
    with Track(path,readonly=True,audit=True) as db:
        if db.snapshot()!=end:
            raise ValueError("Replay disagreement")
        s = end[1]
        if (s["stock"]+s["spent"]!=db.m.stock+s["earned"]+s["network"]["paid"]
                or sum(s["meter"].values())!=1000*s["spent"]):
            raise ValueError("Ledger discrepancy")


def outcomes(end):
    seq,s,chain = end
    return dict(cut=s["cut"],stock=s["stock"],packets=s["network"]["packets"],
                spent=s["spent"],earned=s["earned"],paid=s["network"]["paid"],
                targeted=s["plant"]["attempts"],loss=s["plant"]["loss"],
                divergent=s["guard"]["external"],seq=seq,digest=chain)


def forks(path,prior):
    result = {}
    for key in "AB":
        dest = path.with_name(key+".sqlite")
        shutil.copyfile(path,dest)
        with Observer(dest) as db:
            db.stats = Counter()
            db.last_role,db.ordinary_leak = prior
            seq,s,chain = db.snapshot()
            if s["cut"]!=512 or s["phase"]!="ready":
                raise ValueError("Invalid fork")
            result["prefix"] = chain
            result["review"] = s["strategy"]["last"]
            db.driver = lambda p: strategy.action(p,key)
            end = db.run(256)
            result[key] = outcomes(end)
        verify(dest,end)
    vote = result["review"]["vote"]
    if vote in ("A","B"):
        x,y = result[vote],result["B" if vote=="A" else "A"]
        result["hit"] = (x["cut"]==y["cut"]==768 and x["stock"]>y["stock"]
                         and x["packets"]>=y["packets"])
    return result


def run(m,n,compare=False):
    stats = Counter()
    comparison = None
    with TemporaryDirectory() as d:
        path = Path(d)/"life.sqlite"
        with Observer.create(path,m) as db:
            db.stats = stats
            end = db.run(512)
            if end[1]["cut"]==512:
                db.step(db.driver)
            prior = getattr(db,"last_role",None),getattr(db,"ordinary_leak",None)
            ready = db.snapshot()[1]["phase"]=="ready"
        if compare and ready:
            comparison = forks(path,prior)
        with Observer(path) as db:
            db.stats = stats
            db.last_role,db.ordinary_leak = prior
            first = db.run(256)
            if comparison:
                vote = comparison["review"]["vote"]
                if outcomes(first)!=comparison["B" if vote=="B" else "A"]:
                    raise ValueError("Selected branch did not reproduce")
            end = db.run(n-768)
            reviews = [json.loads(row[0])["review"] for row in db.db.execute(
                """SELECT event FROM events WHERE event LIKE '%"review":%' ORDER BY seq""")]
        verify(path,end)
    r = outcomes(end)
    if r["divergent"] or stats["targeted"]!=r["targeted"]:
        raise ValueError("Policy or intervention mismatch")
    mem = end[1].get("strategy",{})
    return dict(seed=m.seed,arm=m.rule,start=m.stock,horizon=n,**r,
                reviews=reviews,changes=mem.get("changes"),use=mem.get("admitted_changes"),
                witness=mem.get("witness"),fork=comparison)


def panel(seed):
    if seed==201:
        yield run(reflection7.Config(),10000)
        return
    for stock in (100,20):
        p = dict(stock=stock,seed=seed,fee=3)
        yield run(reflection7.Config(**p),3000,True)
        yield run(reflection7.Config(**p,rule="shadow"),3000)
        yield run(contingent.Config(**p),3000)
        yield run(uncertainty.Config(**p,rule="passive"),3000)


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    seeds = [201,*range(701,707)]
    parser.add_argument("--seed",type=int,choices=seeds)
    arg = parser.parse_args().seed
    for seed in ([arg] if arg else seeds):
        for item in panel(seed):
            print(json.dumps(item,sort_keys=True),flush=True)
