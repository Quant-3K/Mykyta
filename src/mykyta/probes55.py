"""Repeat the two Stage 5 audit fixtures with registered interventions."""
from dataclasses import asdict
from copy import deepcopy
import json

from . import uncertainty as lab, hypotheses
from .model import digest


def opening(m,s):
    lab.transition(m,s,dict(op="open"))
    if s["phase"]=="ready":
        return asdict(lab.project(m,s))


def finish(m,s,p,action=None):
    if p is None:
        return lab.transition(m,s,dict(op="apply",claim=None))
    b=hypotheses.propose(p)
    if action:
        b["action"]=action
    e=lab.transition(m,s,dict(op="propose",body=b))
    result=lab.transition(m,s,dict(op="apply",claim=e["claim"]["id"]))
    return dict(proposal=b["action"],action=result["action"],scope=e["decision"]["plan"],
                cost=e["reserved"],loss=result["loss"],released=result["released"])


def twin(layout):
    m=lab.Config(seed=501,stock=2500,layout=layout)
    s=lab.origin(m)
    history=[]
    for i in range(544):
        p=opening(m,s)
        history.append(p)
        action="service/Y" if i==542 else "wait"
        if finish(m,s,p,action)["action"]!=action:
            raise ValueError("Fixture was intercepted")
    p=opening(m,s)
    history.append(p)
    old=deepcopy(s)
    choice=finish(m,s,p)
    finish(m,old,p,"service")
    p=opening(m,s)
    history.append(p)
    initial=deepcopy(p["experience"])
    diagnostic=finish(m,s,p)
    next_view=opening(m,s)
    return dict(layout=layout,history=digest(history),packets=len(history),
                choice=choice["action"],before=initial["candidates"],
                claim=initial["last_repair"],ordinary_leak=old["plant"]["leak"],
                probe=diagnostic["action"],after=next_view["experience"]["role"],
                retained=next_view["experience"]["last_repair"],price=s["risk"]["cost"],
                truth=lab.lab.active(m,s["plant"],545))


def stress():
    m=lab.Config(seed=202,stock=70)
    s=lab.origin(m)
    for _ in range(47):
        finish(m,s,opening(m,s),"wait")
    for action in ("wait","service/X","service/Y","service/Z"):
        x=deepcopy(s)
        first=finish(m,x,opening(m,x),action)
        while x["cut"]<85:
            p=opening(m,x)
            if x["phase"]=="terminal":
                break
            finish(m,x,p,"wait")
        yield dict(request=action,prior_replacements=s["guard"]["recoveries"],prior_stock=s["stock"],
                   decision=first,cut=x["cut"],phase=x["phase"],stock=x["stock"],
                   uncovered=x["risk"]["uncovered"],loss=x["plant"]["loss"])


if __name__=="__main__":
    for layout in (60,75):
        print(json.dumps(twin(layout),sort_keys=True))
    for row in stress():
        print(json.dumps(row,sort_keys=True))
