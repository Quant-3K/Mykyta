"""External audit. No intervention data is returned to a live controller."""
import argparse
from copy import deepcopy
from dataclasses import asdict
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from . import reflection7, strategy, study7, report7
from .model import digest
from .track import Track


def check(test,msg):
    if not test:
        raise ValueError(msg)


def scheduled_b(p):
    if p["observation"]["cut"]%768 >= 512:
        return strategy.action(p,"B")
    return strategy.propose(p)


def branch(db,start,key):
    seq,s,chain = deepcopy(start)
    stop = s["cut"]+256
    while s["cut"]<stop and s["phase"]!="terminal":
        cmd = db.command(s,lambda p:strategy.action(p,key))
        event = db.engine.transition(db.m,s,cmd)
        seq += 1
        chain = digest([chain,seq,cmd,event,s])
    return study7.outcomes((seq,s,chain))


class Inspect(Track):
    def append(self,seq,s,chain,cmd):
        t = s["cut"]
        if cmd["op"]=="propose" and t%768>=512:
            clone = deepcopy(s)
            a = strategy.action(asdict(self.engine.project(self.m,clone)),"A")
            alt = self.engine.transition(self.m,clone,dict(op="propose",body=a))
        result = super().append(seq,s,chain,cmd)
        if cmd["op"]=="propose" and t%768>=512 and t<3000:
            self.differences += int(alt["decision"]["selected"]!=result[2]["decision"]["selected"])
        return result


def run(seed,stock,old):
    m = reflection7.Config(seed=seed,stock=stock)
    windows = []
    with TemporaryDirectory() as d:
        path = Path(d)/"audit.sqlite"
        with Inspect.create(path,m) as db:
            db.differences = 0
            for i,t in enumerate(range(512,3000,768)):
                db.run(t-db.snapshot()[1]["cut"])
                db.step(db.driver)
                start = db.snapshot()
                review = start[1]["strategy"]["last"]
                check(start[1]["phase"]=="ready" and review==old["reviews"][i],"Review mismatch")
                report7.check_review(review)
                vote = review["vote"]
                arms = {a:branch(db,start,a) for a in "AB"}
                if not i:
                    check(start[2]==old["fork"]["prefix"] and all(
                        arms[k]==old["fork"][k] for k in "AB"),"First fork mismatch")
                if t+256>3000:
                    main = db.run(3000-t)
                    check(all(v==old[k] for k,v in study7.outcomes(main).items()),"History mismatch")
                    check(db.differences==old["use"],"Admission mismatch")
                    end = db.run(t+256-3000)
                else:
                    end = db.run(256)
                check(study7.outcomes(end)==arms["B" if vote=="B" else "A"],"Chosen mismatch")
                windows.append(dict(cut=t,prefix=start[2],vote=vote,**arms))
        study7.verify(path,end)
        other = Path(d)/"schedule.sqlite"
        with Track.create(other,m) as db:
            db.driver = scheduled_b
            fixed = db.run(3000)
        study7.verify(other,fixed)
    return dict(seed=seed,start=stock,windows=windows,use=db_use(main),
                original=study7.outcomes(main),scheduled_B=study7.outcomes(fixed))


def db_use(main):
    return main[1]["strategy"]["admitted_changes"]


def panel(seed):
    rows = list(map(json.loads,report7.PANEL.read_text(encoding="utf8").splitlines()))
    for stock in (100,20):
        old = next(r for r in rows if r["seed"]==seed and r["start"]==stock and r["arm"]=="reflective")
        yield run(seed,stock,old)


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--seed",type=int,choices=range(701,707))
    seed = cli.parse_args().seed
    for i in ([seed] if seed else range(701,707)):
        for row in panel(i):
            print(json.dumps(row,sort_keys=True),flush=True)
