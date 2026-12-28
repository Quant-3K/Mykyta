"""Offline Stage 6.6 audit. External interventions are never installed in Track."""
import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory
from . import contingent, exploration, individuate, maintenance, uncertainty
from .study55 import Observer
from .track import Track


def warning(p,b):
    a = b["action"]
    return (a.startswith("service/") and not p["leak"] and p["health"][a[-1]] > 1
            and len(p["experience"]["candidates"]) > 1)


def intervention(p,arm,cut=None,request=None):
    b,r = exploration.decide(p)
    if arm == "fork" and p["observation"]["cut"] == cut:
        return b | dict(action=request)
    if arm == "defer" and not r["trial"] and warning(p,b):
        return individuate.propose(p)
    return b


class Audit(Observer):
    def append(self,seq,s,chain,cmd):
        t = s["cut"]
        h = s["plant"]["health"].copy()
        leak = s["plant"]["leak"]
        ambiguous = len(s["inference"]["candidates"]) > 1
        if t==self.fork and cmd["op"]=="propose":
            self.data["prefix"] = chain
        result = super().append(seq,s,chain,cmd)
        e = result[-1]
        if cmd["op"]=="propose":
            d = e["decision"]
            if t==self.fork:
                self.data["admission"] = [d["selected"],d["issue"]]
            a = d["expected"]
            if a.startswith("service/") and not leak and ambiguous and h[a[-1]]>1:
                self.data.setdefault("warning",t)
            self.data["divergences"] += int(d["different"])
            self.data["blocked_repairs"] += int(d["proposed"].startswith("service/")
                                                and d["proposed"] != d["selected"])
        if cmd["op"]=="apply":
            a = e["action"] or "blocked"
            if a.startswith("service/"):
                port = a[-1]
                kind = "leak" if leak else "ambiguous" if ambiguous else "resolved"
                self.data["kind"][kind] += 1
                self.data["health"][str(h[port])] += 1
                self.data["off_role"] += int(maintenance.active(self.m,s["plant"],t)!=port)
                if kind=="ambiguous" and h[port]>1:
                    self.data["early_ambiguous"] += 1
                x = s.get("exploration",{}).get("last")
                self.data["origin"]["trial" if x and x["trial"]==port else
                                    "external" if s["guard"]["last"]["different"] else "base"] += 1
            if self.trace and 45<=t<60:
                d = s["guard"]["last"] if e["action"] else {}
                self.data["trace"].append([t,d.get("proposed"),a,d.get("issue"),
                                           s["stock"],s["plant"]["leak"]])
        return result


def run(seed,stock,arm,cut=None,request=None,n=3000,trace=False):
    cfg = (uncertainty.Config(seed=seed,stock=stock,fee=3,rule="passive")
           if arm=="passive" else contingent.Config(seed=seed,stock=stock,fee=3))
    data = dict(seed=seed,start=stock,arm=arm,cut_override=cut,request=request,
                kind=Counter(),origin=Counter(),health=Counter(),off_role=0,
                early_ambiguous=0,divergences=0,blocked_repairs=0,trace=[])
    stats = Counter()
    with TemporaryDirectory() as folder:
        path = Path(folder)/"audit.sqlite"
        for part in (0,1):
            with (Audit(path) if part else Audit.create(path,cfg)) as db:
                db.stats,db.data,db.fork,db.trace = stats,data,cut,trace
                if part:
                    db.last_role,db.ordinary_leak = prior
                if arm in ("defer","fork"):
                    db.driver = lambda p: intervention(p,arm,cut,request)
                end = db.run(n//2 if not part else n-n//2)
                prior = getattr(db,"last_role",None),getattr(db,"ordinary_leak",None)
        with Track(path,audit=True,readonly=True) as db:
            if end!=db.snapshot():
                raise ValueError("Replay mismatch")
    _,s,chain = end
    ext = s["guard"]["external"]
    if (ext!=data["divergences"] or (arm in ("passive","original") and ext)
            or (arm=="fork" and ext>1) or s["stock"]+s["spent"]!=stock+s["earned"]+s["network"]["paid"]
            or sum(data["kind"].values())!=stats["targeted"]):
        raise ValueError("Policy or ledger discrepancy")
    return dict(**data,cut=s["cut"],digest=chain,stock=s["stock"],spent=s["spent"],
                paid=s["network"]["paid"],earned=s["earned"],packets=s["network"]["packets"],
                loss=s["plant"]["loss"],targeted=stats["targeted"],meter=s["meter"])


def panel(seed):
    if seed==655:
        for t,actions in [(47,["wait","collect","service",*("inspect/"+k for k in "XYZ")]),(48,[])]:
            for a in actions+["service/"+k for k in "XYZ"]:
                yield run(655,20,"fork",t,a,trace=True)
    for stock in ([100,20] if seed<660 else [100]):
        for arm in (["original","defer","passive"] if seed<660 else ["original","defer"]):
            yield run(seed,stock,arm,trace=seed==655 and stock==20)


if __name__=="__main__":
    args = argparse.ArgumentParser()
    seeds = [*range(651,657),*range(661,667)]
    args.add_argument("--seed",type=int,choices=seeds)
    number = args.parse_args().seed
    for i in ([number] if number else seeds):
        for row in panel(i):
            print(json.dumps(row,sort_keys=True),flush=True)
