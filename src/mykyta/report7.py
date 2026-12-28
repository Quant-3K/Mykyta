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


def check_review(r):
    rows = r["rows"]
    if len(rows)!=4 or any(not x["valid"] for x in rows):
        require(r["vote"]=="hold" and r["reason"]=="incomplete")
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
    require((stock,delivery,vote)==(r["delta"],r["delivery"],r["vote"]))


def summarize(rows):
    by = {(r["seed"],r["start"],r["arm"]):r for r in rows}
    require(len(by)==len(rows)==49)
    for r in rows:
        require(r["divergent"]==0 and r["start"]+r["earned"]+r["paid"]==r["stock"]+r["spent"])
        require(r["cut"]<=r["horizon"]==(10000 if r["seed"]==201 else 3000))
        for v in r["reviews"]:
            check_review(v)
        if r["arm"]=="shadow":
            require(not r["use"])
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
            for key in "AB":
                x = f[key]
                require(stock+x["earned"]+x["paid"]==x["stock"]+x["spent"])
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
