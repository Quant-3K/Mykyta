"""Reconcile released evidence or a freshly generated Stage 6.6 JSONL file."""
import argparse
from collections import Counter
import json
from pathlib import Path

DOCS = Path(__file__).resolve().parents[2]/"docs"


def read(path):
    return list(map(json.loads,path.read_text(encoding="utf8").splitlines()))


def check(ok,reason):
    if not ok:
        raise ValueError(reason)


def totals(rows):
    out = {k:sum(r[k] for r in rows) for k in (
        "stock","packets","targeted","early_ambiguous","off_role","divergences",
        "blocked_repairs","spent","earned","paid","loss")}
    out["finished"] = sum(r["cut"]==3000 for r in rows)
    for field in ("kind","health","origin"):
        out[field] = dict(sum((Counter(r[field]) for r in rows),Counter()))
    out["target_cost"] = 4*out["targeted"]
    out["other"] = out["spent"]-out["target_cost"]-out["loss"]
    return out


def better(a,b):
    return (b["targeted"]<a["targeted"] and b["stock"]>a["stock"]
            and b["packets"]>=a["packets"] and b["finished"]>=a["finished"])


def report(rows):
    try:
        return _report(rows)
    except (KeyError,TypeError,IndexError) as exc:
        raise ValueError("Malformed Stage 6.6 evidence") from exc


def _report(rows):
    old = {(r["seed"],r["start"],r["arm"]):r for r in read(DOCS/"stage65/panel.jsonl")
           if r["price"]==4 and r["live"]}
    lives = {(r["seed"],r["start"],r["arm"]):r for r in rows if r["arm"]!="fork"}
    forks = {(r["cut_override"],r["request"]):r for r in rows if r["arm"]=="fork"}
    check(len(rows)==60 and len(lives)==48 and len(forks)==12,"Incomplete or duplicate rows")
    for r in rows:
        check(all(type(r[k]) is int and r[k]>=0 for k in (
            "cut","targeted","divergences","off_role","early_ambiguous","blocked_repairs",
            "stock","spent","loss","earned","paid","packets")), "Negative or invalid measure")
        check(r["cut"]<=3000 and r["off_role"]<=r["targeted"]<=r["cut"]
              and r["early_ambiguous"]<=r["kind"].get("ambiguous",0)
              and r["blocked_repairs"]<=r["cut"] and r["divergences"]<=r["cut"]
              and r["loss"]==r["meter"]["loss"]/1000
              and r["spent"]>=r["loss"]+4*r["targeted"],"Inconsistent counts")
        check(all(type(v) is int and v>=0 for k in ("kind","origin","health","meter")
                  for v in r[k].values()),"Negative partition")
        check(r["start"]+r["earned"]+r["paid"]==r["stock"]+r["spent"]
              and sum(r["meter"].values())==1000*r["spent"],"Accounting")
        check(all(sum(r[f].values())==r["targeted"] for f in ("origin","kind","health")),
              "Target partition")
    for t in (47,48):
        actions = ["service/"+k for k in "XYZ"]
        if t==47:
            actions += ["wait","collect","service",*("inspect/"+k for k in "XYZ")]
        group = [forks[t,a] for a in actions]
        check(len({r["prefix"] for r in group})==1 and all(
            r["seed"]==655 and r["start"]==20 and r["divergences"]<=1 for r in group),"Fork")
        check(forks[t,"service/X" if t==47 else "service/Y"]["digest"]==
              lives[655,20,"original"]["digest"],"Unchanged fork")
    result = {}
    for start,stock in ((651,100),(651,20),(661,100)):
        block = {}
        for arm in (["original","defer","passive"] if start==651 else ["original","defer"]):
            group = [lives[i,stock,arm] for i in range(start,start+6)]
            if arm!="defer":
                check(not any(r["divergences"] for r in group),"Autonomous divergence")
                if start==651:
                    for r in group:
                        baseline = old[r["seed"],stock,"contingent" if arm=="original" else arm]
                        check(all(r[k]==baseline[k] for k in (
                            "digest","stock","targeted","cut","packets","loss","spent","earned","paid")),
                            "Stage 6.5 mismatch")
            block[arm] = totals(group)
        block["improved"] = better(block["original"],block["defer"])
        labels = Counter()
        for i in range(start,start+6):
            a,b = lives[i,stock,"original"],lives[i,stock,"defer"]
            positive = "warning" in a
            improved = better(totals([a]),totals([b]))
            label = ("T" if positive == improved else "F")+("P" if positive else "N")
            labels[label] += 1
        block["warning_vs_paired_benefit"] = dict(labels)
        result[f"{start}-{start+5}/{stock}"] = block
    return result


if __name__=="__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("file",nargs="?",type=Path,default=DOCS/"stage66/panel.jsonl")
    parser.add_argument("--brief",action="store_true")
    args = parser.parse_args()
    rows = read(args.file)
    result = report(rows)
    if args.brief:
        print("Mykyta 6.6 | Offline evidence check | No local life modified")
        print("60 rows reconciled, 24 Stage 6.5 history digests matched")
        for name,block in result.items():
            print("\nSeeds / initial stock",name)
            print("Arm           Finished  Packets  Repairs  Leakage  Final stock")
            for key in ("original","defer","passive"):
                if key in block:
                    r = block[key]
                    print(f"{key:13} {r['finished']:>5}/6  {r['packets']:>7}  "
                          f"{r['targeted']:>7}  {r['loss']:>7}  {r['stock']:>11}")
            print("External deferral met block criterion:",block["improved"])
        print("\nSeed 655 | one-request interventions")
        for r in rows:
            if r["arm"]=="fork":
                print(r["cut_override"],r["request"],"->",r["admission"][0],"| cuts",r["cut"])
        print("See docs/STAGE-6.6.md for limits and replay instructions.")
    else:
        print(json.dumps(result,sort_keys=True,indent=2))
