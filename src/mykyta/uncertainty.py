"""Profile 55. Bound external leakage independently of the learner."""
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path
from . import boundary, world, maintenance as lab, conformance as base, hypotheses
from .model import digest, Proposal, charge


@lru_cache(maxsize=1)
def build():
    return digest([lab.build()] + [Path(__file__).with_name(n+".py").read_text(encoding="utf8")
                                   for n in ("hypotheses", "uncertainty")])


@dataclass(frozen=True)
class Config(lab.Config):
    schema: int = 55
    run: str = "BENCH-UNCERTAINTY"
    rule: str = "active"
    revision: str = field(default_factory=build)
    fee: int = 0

    def __post_init__(self):
        if (type(self.schema) is not int or self.schema != 55 or self.run != "BENCH-UNCERTAINTY"
                or self.rule not in ("active", "passive") or self.revision != build()
                or type(self.fee) is not int or self.fee not in (0, 3)):
            raise ValueError("Unsupported profile 55")
        lab.Config(**{k: v for k,v in asdict(self).items()
                      if k not in ("schema","run","revision","rule","fee")})


@dataclass(frozen=True)
class Packet(lab.Packet):
    fee: int


def origin(m):
    s = lab.origin(m)
    s["inference"] = hypotheses.empty()
    s["risk"] = dict(receipt=None, booking=None, tests=0, cost=0, changes=0,
                     released=0, exposed=0, uncovered=0, last=None)
    s["meter"]["diagnostics"] = 0
    return s


def project(m,s):
    p = s["plant"]
    return Packet(**vars(boundary.project(m,s)), health=p["health"].copy(),
                  leak=p["leak"], experience=s["inference"], rule=m.rule, fee=m.fee)


def envelope(health, ticks):
    # Any active channel, no credit for repair, first decay at this apply.
    return 2 * max(0, ticks - max(0, min(health.values()) - 1))


def preview(v, guard, built, health, action, fee):
    test = action in ("inspect/X","inspect/Y","inspect/Z")
    aux = action in ("service/X","service/Y","service/Z")
    inner = "scan" if test else "service" if aux else action
    g = guard.copy()
    d = base.decide(v, g, built, inner)
    selected = d["selected"] if d["issue"] else action
    price = (world.COST | boundary.PRICES)[d["selected"]] + (fee if test and not d["issue"] else 0)
    cash = v["stock"]
    home = g["home"]
    opening = v["cut"]
    rescue = d["witness"]
    if rescue is None:
        rescue = "wait"
    bridge = guard["bridge"] == opening and cash < 11
    if bridge:
        threshold, kind = 0, "settlement"
    elif home is None:
        threshold, kind = 3 + envelope(health,3), "three"
    else:
        dist = base.distance(v["cell"], home)
        repair = int(g["drive"] < dist)
        steps = max(dist + repair, 9 - (opening-g["harvest"]))
        # Keep the nominal travel floor at every prefix, even on fast returns.
        threshold = d["minimum"] + envelope(health, steps)
        kind = "return"
    # Respect the old guard as well. Never claim its witness when unavailable.
    if cash < threshold or d["witness"] is None:
        kind = "uncovered"
    if home is None:
        alternative = price + threshold
    else:
        # Roll the known recovery reference one step forward. A non-collection
        # cannot empty a known deposit. No credit for a new discovery or income.
        step = d["selected"]
        cell, drive = v["cell"], g["drive"]
        if step in world.DELTAS and drive:
            cell, drive = v["exits"][step], drive-1
        if step == "service":
            drive = 12
        stamp = opening if step=="collect" and cell==home else g["harvest"]
        delay = max(0, 9 - (opening + 1 - stamp))
        dist = base.distance(cell,home)
        repair = int(drive < dist)
        travel = dist + repair
        next_floor = 11 + 2*dist + 5*repair if dist else 2 + delay
        alternative = price + 1 + next_floor + envelope(health,1+max(travel,delay))
    replace = (selected != rescue and cash < alternative and
               (kind != "uncovered" or price > cash))
    if replace:
        selected = rescue
    return selected, dict(scope=kind, fallback=rescue, required=threshold,
                          alternative=alternative, overridden=replace)


def transition(m,s,cmd):
    op,t = cmd["op"],s["cut"]
    plant,risk,g = s["plant"],s["risk"],s["guard"]
    if op == "propose":
        raw = Proposal.parse(cmd["body"])
        packet = project(m,s)
        v = packet.observation
        if (raw.run,raw.cut,raw.job) != (v["run"],v["cut"],v["job"]):
            raise ValueError("Stale binding")
        expected = hypotheses.propose(asdict(packet))
        selected, plan = preview(v,g,packet.built,packet.health,raw.action,m.fee)
        test = selected.startswith("inspect/")
        underlying = "scan" if test else selected
        prev = g["external"]
        # Preserve the nominal guard's incident record when it rejects the input.
        shadow = "scan" if raw.action in ("inspect/X","inspect/Y","inspect/Z") else raw.action
        inner = underlying if plan["overridden"] else shadow
        e = lab.transition(m,s,dict(op=op,body=cmd["body"] | dict(action=inner)))
        if e["decision"]["selected"] != underlying:
            raise ValueError("Preview differed from admission")
        if plan["overridden"]:
            risk["changes"] += 1
            g["families"]["margin"] += 1
            g["recoveries"] += 1
            s["incidents"] += 1
        g["external"] = prev + int(asdict(raw) != expected)
        e["decision"].update(selected=selected,proposed=raw.action,expected=expected["action"],
                             different=asdict(raw)!=expected,plan=plan)
        if plan["overridden"]:
            e["decision"]["issue"] = "exposure"
        risk["uncovered"] += int(plan["scope"]=="uncovered")
        risk["last"] = plan
        basis = s["reserved"]
        extra = m.fee if test else 0
        bound = min(envelope(plant["health"],1),s["stock"]-basis-extra)
        if bound < 0:
            raise ValueError("Unfunded action")
        booking = dict(inner=s["claim"],selected=selected,basis=basis,extra=extra,bound=bound)
        risk["booking"] = booking
        s["reserved"] = basis+extra+bound
        s["claim"] = dict(id=digest(booking),body=cmd["body"] | dict(action=selected))
        e.update(claim=s["claim"],reserved=s["reserved"],exposure=bound)
    elif op == "apply":
        b = risk["booking"]
        prior = plant["health"].copy()
        if b:
            if (cmd["claim"]!=digest(b) or s["claim"]["id"]!=cmd["claim"]
                    or s["claim"]["body"] != b["inner"]["body"] | dict(action=b["selected"])
                    or s["reserved"] != b["basis"]+b["extra"]+b["bound"]):
                raise ValueError("Changed exposure binding")
            s.update(claim=b["inner"],reserved=b["basis"])
            charge(s,b["extra"])
            s["meter"]["diagnostics"] += 1000*b["extra"]
        elif s["phase"]!="blocked" or s["stock"] or cmd["claim"] is not None:
            raise ValueError("Missing booking")
        e = lab.transition(m,s,dict(op="apply",claim=b["inner"]["id"] if b else None))
        bound = b["bound"] if b else 0
        if e["loss"]>bound:
            raise ValueError("Leak exceeded exposure")
        risk.update(booking=None,receipt=None)
        risk["exposed"] += bound
        risk["released"] += bound-e["loss"]
        if b:
            a = b["selected"]
            e.update(action=a,claim=cmd["claim"],released=bound-e["loss"])
            if a.startswith("inspect/"):
                port = a[-1]
                # Paid sensor on a private copy at this cut, no write to live health.
                trial = plant["health"] | {port:0}
                muted = trial[lab.active(m,plant,t)] == 0
                risk["receipt"] = dict(t=t,port=port,muted=muted)
                risk["tests"] += 1
                risk["cost"] += b["basis"]+b["extra"]
            elif a.startswith("service/"):
                risk["receipt"] = dict(t=t,port=a[-1],prior=prior[a[-1]])
    else:
        e = lab.transition(m,s,cmd)
        if op=="open" and s["phase"]=="ready" and t:
            hypotheses.update(s["inference"],plant["health"],plant["leak"],risk["receipt"],t-1)
            risk["receipt"] = None
    if (sum(s["meter"].values())!=1000*s["spent"] or s["stock"]<s["reserved"]
            or risk["exposed"]-risk["released"]!=plant["loss"]):
        raise ValueError("Stage 5.5 ledger mismatch")
    return e


class Uncertainty(lab.Maintenance):
    config_type = Config
    origin = staticmethod(origin)
    project = staticmethod(project)
    transition = staticmethod(transition)
