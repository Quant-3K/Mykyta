"""Read-only checks of the published research records. No local life is opened."""
from pathlib import Path
from hashlib import sha256
import argparse
import json
from . import report66, report7
from .audit75 import check

DOCS = report66.DOCS
PANEL = DOCS/"stage75/panel.jsonl"


def integrity(root=DOCS):
    index = (root/"stage75/SHA256SUMS").read_text(encoding="utf8").splitlines()
    expected = {line.split("  ",1)[1]:line.split("  ",1)[0] for line in index}
    files = [*root.rglob("*.jsonl"),*root.rglob("summary.json"),
             root/"stage3-results.txt",root/"stage75/sources.csv"]
    check(len(index)==len(expected)==len(files),"Evidence inventory mismatch")
    for f in files:
        content = f.read_text(encoding="utf8").encode()
        check(sha256(content).hexdigest()==expected.get(f.relative_to(root).as_posix()),
              "Evidence changed: "+f.name)


def historical():
    checked = omitted = 0
    for f in sorted(DOCS.rglob("*.jsonl")):
        if f.parent.name=="stage75":
            continue
        for x in report66.read(f):
            if f.name in ("stage5-endurance.jsonl","stage5-panel.jsonl"):
                x["start"] = 100
            fields = ("stock","earned","paid","start","spent")
            if not all(k in x for k in fields):
                omitted += 1
                continue
            check(all(report7.natural(x[k]) for k in fields) and
                  x["start"]+x["earned"]+x["paid"]==x["stock"]+x["spent"],str(f))
            checked += 1
    for name,mod in (("stage66",report66.report),("stage7",report7.summarize)):
        path = DOCS/name
        check(mod(report66.read(path/"panel.jsonl"))==json.loads(
            (path/"summary.json").read_text(encoding="utf8")),name)
    return dict(ledger_rows=checked,without_fields=omitted)


def totals(lives):
    return dict(finished=sum(x["cut"]==3000 for x in lives),
                **{k:sum(x[k] for x in lives) for k in ("stock","packets","targeted","loss","divergent")})


def report(rows):
    old = {(x["seed"],x["start"],x["arm"]):x for x in report66.read(report7.PANEL)}
    by = {(r["seed"],r["start"]):r for r in rows}
    check(len(rows)==12 and set(by)=={(i,n) for i in range(701,707) for n in (20,100)},"Panel keys")
    result = historical()
    for n in (100,20):
        arms = {"reflective":[],"scheduled_A":[],"scheduled_B":[]}
        scores = [dict(hits=0,calls=0,hold=0,A=0,B=0,always_B_hits=0) for _ in range(4)]
        deltas = []
        for i in range(701,707):
            r = by[i,n]
            orig = old[i,n,"reflective"]
            report7.outcome(r["original"],n,3000)
            check(all(orig[k]==v for k,v in r["original"].items()) and r["use"]==orig["use"],"Original mismatch")
            report7.outcome(r["scheduled_B"],n,3000)
            check(len(r["windows"])==4,"Missing review")
            arms["reflective"].append(orig)
            arms["scheduled_A"].append(old[i,n,"shadow"])
            arms["scheduled_B"].append(r["scheduled_B"])
            deltas.append(orig["stock"]-r["scheduled_B"]["stock"])
            for j,w in enumerate(r["windows"]):
                t,v = w["cut"],w["vote"]
                check(t==512+j*768 and v==orig["reviews"][j]["vote"],"Review identity")
                report7.chain(w["prefix"])
                if j==0:
                    check(all(orig["fork"][k]==w[k] for k in ("A","B","prefix")),"First fork")
                for key in "AB":
                    report7.outcome(w[key],n,t+256)
                    check(w[key]["cut"]>=t and w[key]["divergent"]<=256,"Branch bounds")
                check(w["B" if v=="B" else "A"]["divergent"]==0,"Chosen divergence")
                def hit(a,b):
                    return (a["cut"]==b["cut"]==t+256 and a["stock"]>b["stock"]
                            and a["packets"]>=b["packets"])
                cell = scores[j]
                cell[v] += 1
                cell["always_B_hits"] += hit(w["B"],w["A"])
                if v!="hold":
                    cell["calls"] += 1
                    cell["hits"] += hit(w[v],w["A" if v=="B" else "B"])
        out = {k:totals(lives) for k,lives in arms.items()}
        main = out["reflective"]
        out["selection_advantage"] = all(main["finished"]>=out[k]["finished"] and
            main["packets"]>=out[k]["packets"] and main["stock"]>out[k]["stock"]
            for k in ("scheduled_A","scheduled_B"))
        result[str(n)] = dict(out,review_scores=scores,paired_stock_vs_B=deltas)
    return result


if __name__=="__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("file",nargs="?",type=Path,default=PANEL)
    cli.add_argument("--brief",action="store_true")
    args = cli.parse_args()
    integrity()
    data = report(report66.read(args.file))
    if args.file==PANEL:
        check(data==json.loads(PANEL.with_name("summary.json").read_text(encoding="utf8")),
              "Stage 7.5 summary mismatch")
    if args.brief:
        print("Stage 7.5 | Published evidence only | No simulation or local DB changes")
        print("Ledger rows checked",data["ledger_rows"],"| without fields",data["without_fields"])
        for n in ("100","20"):
            d = data[n]
            print("\nOpening stock",n,"| aggregate selection criterion",d["selection_advantage"])
            for key in ("reflective","scheduled_A","scheduled_B"):
                print(key,d[key]["finished"],"completed,",d[key]["packets"],"packets,",d[key]["stock"],"stock")
            for j,c in enumerate(d["review_scores"]):
                print("Review",j+1,"| hits / decisive",c["hits"],"/",c["calls"],"| hold",c["hold"])
        print("Costs are simulated. No full QT or MFSR certificate. See docs/STAGE-7.5.md")
    else:
        print(json.dumps(data,sort_keys=True,indent=2))
