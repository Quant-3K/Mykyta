"""Compute registered Stage 7 outcomes from checked JSON lines."""
from collections import Counter
from pathlib import Path
import argparse
import json

PANEL = Path(__file__).resolve().parents[2]/"docs/stage7/panel.jsonl"
ARMS = ("reflective","shadow","contingent","passive")


def require(test):
    if not test:
        raise ValueError("Inconsistent Stage 7 evidence")


def natural(n):
    return type(n) is int and n>=0


def chain(value):
    require(isinstance(value,str) and len(value)==64 and all(c in "0123456789abcdef" for c in value))


def outcome(x,stock,horizon):
    require(all(natural(x[k]) for k in ("cut","stock","earned","paid","packets",
                "loss","targeted","seq","spent","divergent")))
    require(stock+x["earned"]+x["paid"]==x["stock"]+x["spent"])
    require(x["cut"]<=horizon and x["targeted"]<=x["cut"] and x["loss"]<=x["spent"])
    require(2*x["packets"]-x["paid"] in (0,2) and x["packets"]<=(x["cut"]+1)//2)
    require(2*x["cut"]<=x["seq"]<=3*x["cut"]+1 and x["divergent"]<=x["cut"])
    if x["cut"]<horizon:
        require(x["stock"]==0 and x["paid"]==2*x["packets"] and x["seq"]>2*x["cut"])
    chain(x["digest"])


def validate_life(r):
    outcome(r,r["start"],r["horizon"])
    require(r["divergent"]==0)
    if r["arm"] not in ("reflective","shadow"):
        require(r["reviews"]==[] and all(r[k] is None for k in ("fork","use","changes","witness")))
        return
    if r["arm"]=="shadow" or r["seed"]==201:
        require(r["fork"] is None)
    require(natural(r["use"]) and natural(r["changes"]))
    possible = list(range(512,r["cut"],768))
    actual = [v["cut"] for v in r["reviews"]]
    require(actual==sorted(set(actual)) and set(actual)<=set(possible))
    # Unfunded cycles have no proposal. A completely funded history cannot skip reviews.
    if r["seq"]==3*r["cut"] and r["cut"]==r["horizon"]:
        require(actual==possible)
    votes = []
    windows = []
    for v in r["reviews"]:
        check_review(v)
        if v["vote"]!="hold":
            votes.append(v["vote"])
        if v["vote"]=="B" and r["arm"]=="reflective":
            windows.append(range(v["cut"],min(v["cut"]+256,r["cut"])))
    require(sum(x!=y for x,y in zip(votes,votes[1:]))==r["changes"])
    require(r["use"]<=sum(map(len,windows)))
    w = r["witness"]
    if r["use"]:
        require(isinstance(w,dict) and natural(w["cut"]) and any(w["cut"] in win for win in windows))
        require(all(isinstance(w[k],str) and w[k] for k in "AB") and w["A"]!=w["B"])
    else:
        require(w is None)


def check_review(r):
    rows = r["rows"]
    require(natural(r["cut"]) and len(rows)<=4)
    for x in rows:
        require(type(x["valid"]) is bool and x["arm"] in ("A","B"))
        if x["valid"]:
            require(type(x["net"]) is int and natural(x["packets"]) and x["packets"]<=64)
        else:
            require(x["net"] is None and x["packets"] is None)
    if len(rows)!=4 or any(not x["valid"] for x in rows):
        require(r["vote"]=="hold" and r["reason"]=="incomplete" and r["delta"] is None and r["delivery"] is None)
        return
    require("".join(x["arm"] for x in rows)=="ABBA")
    a,b,c,d = rows
    stock = b["net"]+c["net"]-a["net"]-d["net"]
    delivery = b["packets"]+c["packets"]-a["packets"]-d["packets"]
    vote = "hold"
    if stock>=8 and delivery>=0:
        vote = "B"
    if stock<=-8 and delivery<=0:
        vote = "A"
    require(r["reason"]==("uncertain" if vote=="hold" else "evidence"))
    require((stock,delivery,vote)==(r["delta"],r["delivery"],r["vote"]))


def summarize(rows):
    try:
        return _summarize(rows)
    except (KeyError,TypeError,IndexError) as exc:
        raise ValueError("Malformed Stage 7 evidence") from exc


def _summarize(rows):
    by = {(r["seed"],r["start"],r["arm"]):r for r in rows}
    require(len(by)==len(rows)==49)
    require(set(by)=={(i,s,a) for i in range(701,707) for s in (100,20) for a in ARMS}
            | {(201,100,"reflective")})
    for r in rows:
        validate_life(r)
        require(r["cut"]<=r["horizon"]==(10000 if r["seed"]==201 else 3000))
    result = {}
    for stock in (100,20):
        groups = {arm:[by[i,stock,arm] for i in range(701,707)] for arm in ARMS}
        block = {}
        for arm,g in groups.items():
            block[arm] = dict(finished=sum(x["cut"]==3000 for x in g),
                              **{f:sum(x[f] for x in g) for f in ("stock","packets","loss","targeted")})
        calls = Counter()
        hits = 0
        for r in groups["reflective"]:
            f = r["fork"]
            if f is None:
                require(r["cut"]<=512)
                continue
            require(r["reviews"][0]==f["review"] and f["review"]["cut"]==512)
            vote = f["review"]["vote"]
            calls[vote] += 1
            chain(f["prefix"])
            require(("hit" in f)==(vote!="hold"))
            if "hit" in f:
                require(type(f["hit"]) is bool)
            for key in "AB":
                x = f[key]
                outcome(x,stock,768)
                require(512<=x["cut"] and x["divergent"]<=256)
            require(f["B" if vote=="B" else "A"]["divergent"]==0)
            if vote!="hold":
                a,b = (f["A"],f["B"]) if vote=="A" else (f["B"],f["A"])
                hit = a["cut"]==b["cut"]==768 and a["stock"]>b["stock"] and a["packets"]>=b["packets"]
                require(hit==f["hit"])
                hits += hit
        decisive = calls["A"]+calls["B"]
        use = sum(r["use"] for r in groups["reflective"])
        change = sum(r["changes"] for r in groups["reflective"])
        a = block["reflective"]
        benefit = all(a["stock"]>b["stock"] and a["finished"]>=b["finished"]
                      and a["packets"]>=b["packets"] for k,b in block.items() if k!="reflective")
        result[str(stock)] = dict(block,first_votes=dict(calls),hits=hits,decisive=decisive,
                                  changed_actions=use,reversals=change,mechanism=use>0,
                                  predictive=decisive>=4 and 4*hits>=3*decisive,benefit=benefit)
    long = by[201,100,"reflective"]
    result["endurance"] = {k:long[k] for k in ("cut","stock","packets","targeted","use","changes")}
    return result


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("file",nargs="?",type=Path,default=PANEL)
    arg = cli.parse_args()
    print(json.dumps(summarize(list(map(json.loads,arg.file.read_text(encoding="utf8").splitlines()))),
                     indent=2,sort_keys=True))
