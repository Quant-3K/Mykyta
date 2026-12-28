"""Fixed panel. Observer reads simulator truth only after the transition."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import argparse
from . import maintenance as plant, uncertainty as engine
from .track import Track


class Observer(Track):
    def append(self,seq,s,chain,cmd):
        t = s["cut"]
        before = s["plant"]["health"].copy()
        balance = s["stock"]
        reserved = s["reserved"]
        result = super().append(seq,s,chain,cmd)
        ev = result[-1]
        stats = self.stats
        if cmd["op"] == "apply":
            port = plant.active(self.m,s["plant"],t)
            self.ordinary_leak = before[port] <= 1
            self.last_role = port
            if self.m.schema in (55,6,65,7) and balance-s["stock"] > reserved:
                raise ValueError("Exposure under-reserved")
            if ev["action"] and ev["action"].startswith("service/"):
                stats["targeted"] += 1
        if self.m.schema in (55,6,65,7) and cmd["op"]=="open" and t and s["phase"]=="ready":
            mem=s["inference"]
            if self.last_role not in mem["candidates"] or mem["role"] not in (None,self.last_role):
                raise ValueError("Role mismatch")
            claim=mem["last_repair"]
            if claim and claim["cut"] == t-1:
                status=claim["status"]
                stats[status] += 1
                if status in ("necessary","not_necessary") and (
                        self.ordinary_leak != (status=="necessary") or s["plant"]["leak"]):
                    raise ValueError("False definite retrospective claim")
        return result


def run(m,n):
    stats=dict(targeted=0,necessary=0,not_necessary=0,no_recovery=0,unresolved=0)
    with TemporaryDirectory() as d:
        path=Path(d)/"study.sqlite"
        with Observer.create(path,m) as db:
            db.stats=stats
            db.run(n//2)
            role=getattr(db,"last_role",None)
            leak=getattr(db,"ordinary_leak",None)
        with Observer(path) as db:
            db.stats,db.last_role,db.ordinary_leak=stats,role,leak
            expected=db.run(n-n//2)
        with Track(path,audit=True,readonly=True) as db:
            if expected!=db.snapshot():
                raise ValueError("Durability mismatch")
            seq,s,chain=expected
            r=s.get("risk",{})
            mem=s.get("inference",{})
            if s["guard"]["external"] or s["spent"]+s["stock"]!=m.stock+s["network"]["paid"]+s["earned"]:
                raise ValueError("Policy or accounting mismatch")
            if m.schema==6:
                model=s["self_model"]
                stats.update({k:model[k] for k in ("counts","scored","squared","misses","censored")})
                stats["pending"]=int(model["pending"] is not None)
            return dict(seed=m.seed,profile=m.schema,rule=m.rule,fee=getattr(m,"fee",None),
                        start=m.stock,horizon=n,cut=s["cut"],seq=seq,digest=chain,
                        stock=s["stock"],spent=s["spent"],earned=s["earned"],paid=s["network"]["paid"],
                        packets=s["network"]["packets"],eligible=(n+1)//2,loss=s["plant"]["loss"],
                        tests=r.get("tests"),test_cost=r.get("cost"),released=r.get("released"),
                        exposed=r.get("exposed"),uncovered=r.get("uncovered"),overrides=r.get("changes"),
                        unknown=mem.get("unknown"),resolved=mem.get("resolved"),
                        substitutions=s["guard"]["recoveries"],**(stats if m.schema in (55,6,65,7) else dict(targeted=stats["targeted"])))


def panel(seed):
    if seed==201:
        yield run(engine.Config(seed=seed),100000)
    else:
        for m in [plant.Config(seed=seed),engine.Config(seed=seed,rule="passive"),
                  engine.Config(seed=seed),engine.Config(seed=seed,fee=3),
                  engine.Config(seed=seed,fee=3,stock=20)]:
            yield run(m,3000)


if __name__=="__main__":
    args=argparse.ArgumentParser()
    args.add_argument("--seed",type=int,choices=[201,*range(551,557)])
    seed=args.parse_args().seed
    for number in ([seed] if seed else [*range(551,557),201]):
        for item in panel(number):
            print(json.dumps(item,sort_keys=True),flush=True)
