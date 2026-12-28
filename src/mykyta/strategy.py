"""Public, finite within-life policy comparison. MFSR-15 §§3,11,13."""
from . import hypotheses, exploration

BLOCK = 128
ORDER = "ABBA"
TEST = BLOCK*len(ORDER)
CYCLE = TEST+256


def empty():
    return dict(rows=[], anchor=None, contaminated=False, last=None, reviews=0,
                votes={"A":0,"B":0,"hold":0}, changes=0, prior=None,
                admitted_changes=0, witness=None)


def evaluate(rows):
    if (len(rows)!=4 or [r["arm"] for r in rows]!=list(ORDER)
            or not all(r["valid"] for r in rows)):
        return dict(vote="hold",delta=None,delivery=None,reason="incomplete")
    def contrast(key):
        return sum(r[key]*(1 if r["arm"]=="B" else -1) for r in rows)
    d,n = contrast("net"),contrast("packets")
    vote = "B" if d>=8 and n>=0 else "A" if d<=-8 and n<=0 else "hold"
    return dict(vote=vote,delta=d,delivery=n,reason="evidence" if vote!="hold" else "uncertain")


def observe(m,t,stock,packets):
    """Called only on funded openings. Missing boundaries invalidate a block."""
    pos = t%CYCLE
    if pos>TEST or pos%BLOCK:
        return
    if pos==0:
        m.update(rows=[],anchor=None,contaminated=False)
    else:
        a = m["anchor"]
        valid = bool(a and a["cut"]==t-BLOCK and not m["contaminated"])
        m["rows"].append(dict(arm=ORDER[pos//BLOCK-1],valid=valid,
                              net=stock-a["stock"] if valid else None,
                              packets=packets-a["packets"] if valid else None))
    m.update(anchor=dict(cut=t,stock=stock,packets=packets),contaminated=False)
    if pos==TEST:
        r = evaluate(m["rows"])
        m["last"] = dict(cut=t,rows=m["rows"].copy(),**r)
        m["reviews"] += 1
        m["votes"][r["vote"]] += 1
        if r["vote"]!="hold":
            m["changes"] += int(m["prior"] not in (None,r["vote"]))
            m["prior"] = r["vote"]


def arm(t,rule,review):
    pos = t%CYCLE
    if pos<TEST:
        return ORDER[pos//BLOCK]
    if (rule=="reflective" and review and review["cut"]==t-pos+TEST
            and evaluate(review["rows"])["vote"]=="B"):
        return "B"
    return "A"


def action(p,key):
    if key=="A":
        return exploration.propose(p | dict(rule="contingent"))
    if key=="B":
        return hypotheses.propose(p | dict(rule="passive"))
    raise ValueError("Unknown strategy")


def propose(p):
    return action(p,arm(p["observation"]["cut"],p["rule"],p["review"]))
