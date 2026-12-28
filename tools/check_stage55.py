"""Offline audit of registered summaries. Regenerate with src.mykyta.study55."""
from pathlib import Path
from statistics import mean
import json

ROOT=Path(__file__).resolve().parents[1]/"docs"/"stage55"


def require(ok,msg):
    if not ok:
        raise ValueError(msg)


def read(name):
    return [json.loads(row) for row in (ROOT/(name+".jsonl")).read_text().splitlines()]


def check(row):
    n=row["horizon"]
    require(0 <= row["cut"] <= n and row["eligible"] == (n+1)//2,"horizon")
    require(0 <= row["packets"] <= (row["cut"]+1)//2,"packets")
    require(row["stock"]>=0 and row["spent"]+row["stock"]==row["start"]+row["earned"]+row["paid"],"stock")
    if row["profile"]==55:
        require(0<=row["released"]<=row["exposed"] and row["exposed"]-row["released"]==row["loss"],"exposure")
        require(row["test_cost"]==row["tests"]*(1+row["fee"]),"price")
        require(row["rule"]!="passive" or row["tests"]==0,"passive tested")
        require(row["resolved"]+row["unknown"]<=row["cut"],"observations")
        require(sum(row[k] for k in ("necessary","not_necessary","no_recovery","unresolved"))<=row["targeted"],"claims")


def check_panel(name,seeds,arms):
    rows=read(name)
    keys={(x["seed"],x["profile"],x["rule"],x["fee"],x["start"]) for x in rows}
    require(len(keys)==len(rows) and keys=={(seed,*arm) for seed in seeds for arm in arms},"missing arm")
    for row in rows:
        require(row["horizon"]==3000,"panel horizon")
        check(row)
    for arm in arms:
        group=[r for r in rows if (r["profile"],r["rule"],r["fee"],r["start"])==arm]
        print(name,arm,"survivors",sum(x["cut"]==3000 for x in group),
              "mean stock, packets, tests, loss",*[round(mean(x[k] or 0 for x in group),2)
              for k in ("stock","packets","tests","loss")])


if __name__=="__main__":
    for prefix in ("initial-", ""):
        a,b,*stress=read(prefix+"probes")
        require(a["history"]==b["history"] and len(stress)==4,"fixtures")
        for r in (a,b):
            require(r["claim"]==r["retained"] and r["claim"]["status"]=="unresolved","rewritten claim")
            require(r["after"]==r["truth"] and r["before"]==["Y","Z"],"test failed")
        end,=read(prefix+"endurance")
        check(end)
        require(end["horizon"]==100000 and end["seed"]==201,"endurance")
        print(prefix+"endurance",end["cut"],end["seq"],end["stock"])
    arms=[(5,"adaptive",None,100),(55,"passive",0,100),(55,"active",0,100),
          (55,"active",3,100),(55,"active",3,20)]
    for name in ("initial","panel"):
        check_panel(name,range(551,557),arms)
    check_panel("low",range(557,563),[(55,"passive",0,20),(55,"active",0,20),(55,"active",3,20)])
