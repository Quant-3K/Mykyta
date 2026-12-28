"""Stage 4.6. UO sections 4 and 5.1, closed-world replenishment contract."""
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path

from . import boundary, individuate, world
from .model import Proposal, digest


@lru_cache(maxsize=1)
def build():
    names = ("conformance", "boundary", "individuate", "reflect", "mind",
             "explorer", "world", "model")
    return digest({n: Path(__file__).with_name(n + ".py").read_text(encoding="utf8")
                   for n in names})


@dataclass(frozen=True)
class Config(boundary.Config):
    schema: int = 46
    run: str = "BENCH-CONFORMANCE"
    revision: str = field(default_factory=build)

    def __post_init__(self):
        if (type(self.schema) is not int or self.schema != 46 or self.run != "BENCH-CONFORMANCE"
                or self.revision != build() or self.mode != "active"):
            raise ValueError("Unsupported Stage 4.6 revision or manifest")
        boundary.Config(**{k: v for k, v in asdict(self).items()
                           if k not in ("schema", "run", "revision")})


def origin(m):
    s = boundary.origin(m)
    s["guard"] = dict(home=None, harvest=None, bridge=-1, drive=12, coverage="unassessed",
                      external=0, recoveries=0, families=dict(invalid=0, price=0, margin=0),
                      last=None, uncovered=0)
    s["meter"] = dict(sense=0, memory=0, update=0, plan=0, gate=0, unused=0, effects=0)
    return s


def distance(x, y):
    return abs(x // 5 - y // 5) + abs(x % 5 - y % 5)


def witness(v, g):
    """Return an executable recovery step and sufficient stock AFTER opening."""
    cell, home = v["cell"], g["home"]
    d = distance(cell, home)
    if d:
        repair = g["drive"] < d
        step = "service" if repair else next(
            a for a, y in sorted(v["exits"].items()) if distance(y, home) < d)
        return step, 11 + 2*d + 5*repair
    delay = max(0, 9 - (v["cut"] - g["harvest"]))
    return ("wait" if delay else "collect"), 2 + delay


def decide(v, g, built, a):
    """Uses public observation, executed history and assembly status only."""
    cell, cash = v["cell"], v["stock"]
    certain = (not v["warning"] and v["signal"] == 1) or bool(
        v["reading"] and v["reading"]["present"])
    if certain:
        g.update(home=cell, harvest=v["cut"] - 9)
    home = g["home"]
    if g["bridge"] == v["cut"] and cash < 11:
        rescue, minimum, coverage = "wait", 0, "renewal"
    elif home is None:
        rescue, minimum = "wait", 3
        coverage = "three-openings" if cash >= minimum else "uncovered"
    else:
        rescue, minimum = witness(v, g)
        coverage = "renewal" if cash >= minimum else "uncovered"
    prices = world.COST | {k: p for k, p in boundary.PRICES.items()
                           if (k == "assemble") != built}
    if a not in prices or (a in world.DELTAS and a not in v["exits"]):
        issue = "invalid"
    elif cash < prices[a]:
        issue = "price"
    else:
        issue = None
        if home is None:
            margin = 3
        else:
            target = v["exits"].get(a, cell)
            d = max(distance(target, home), distance(cell, home))
            margin = 12 + (2*d + 5 if d else 0)
        if a != rescue and cash - prices[a] < margin:
            issue = "margin"
    if coverage == "uncovered":
        # No certificate. Permit physically valid attempts at recovery only as
        # explicitly uncovered bench activity, never label them protected.
        chosen = a if issue in (None, "margin") else "wait"
        if issue == "margin":
            issue = None
    else:
        chosen = rescue if issue else a
    if g["coverage"] == "renewal" and coverage != "renewal":
        raise ValueError("Renewal invariant violated")
    if chosen == "collect" and coverage == "renewal" and rescue == "collect":
        g["bridge"] = v["cut"] + 1
    return dict(coverage=coverage, witness=rescue if coverage != "uncovered" else None,
                minimum=minimum, selected=chosen, issue=issue)


def meter_open(s, rows, learning):
    # Engineering tariff: one prepaid slot = 1000 milliunits. No extra debit.
    bill = dict(sense=200, memory=100 + rows, update=150 if learning else 0,
                plan=200, gate=150)
    bill["unused"] = 1000 - sum(bill.values())
    if bill["unused"] < 0:
        raise ValueError("Unpriced memory capacity")
    for k, value in bill.items():
        s["meter"][k] += value
    return bill


def transition(m, s, cmd):
    op, g = cmd["op"], s["guard"]
    decision = None
    before = s["spent"]
    if op == "open":
        rows = len(s["memory"]["tables"])
        if rows > 200:
            raise ValueError("Unpriced memory capacity")
        learning = s["memory"]["forecast"] is not None
    if op == "propose":
        p = Proposal.parse(cmd["body"])
        packet = boundary.project(m, s)
        v = packet.observation
        if (p.run, p.cut, p.job) != (v["run"], v["cut"], v["job"]):
            raise ValueError("Stale public binding")
        expected = individuate.propose(asdict(packet))
        decision = decide(v, g, packet.built, p.action)
        external = expected != cmd["body"]
        decision.update(expected=expected["action"], different=external, proposed=p.action)
        g["external"] += int(external)
        g["uncovered"] += int(decision["coverage"] == "uncovered")
        g["coverage"] = decision["coverage"]
        if decision["issue"]:
            g["families"][decision["issue"]] += 1
            s["incidents"] += 1
            g["recoveries"] += int(decision["witness"] is not None)
        g["last"] = decision
        cmd = dict(op=op, body=cmd["body"] | dict(action=decision["selected"]))
    e = boundary.transition(m, s, cmd)
    if op == "open" and s["phase"] == "terminal" and g["coverage"] == "renewal":
        raise ValueError("Unexpected terminal inside renewal region")
    if decision:
        if e["kind"] != "reserved":
            raise ValueError("Unexecutable selected route")
        e["decision"] = decision
    if op == "open" and s["phase"] == "ready":
        e["tariff"] = meter_open(s, rows, learning)
        # A public hit establishes a renewable cell even under ambiguous signals.
        v = world.view(m, s)
        hit = v.trials.get(str(v.cell), {})
        if g["home"] is None and hit.get("hits", 0):
            g.update(home=v.cell, harvest=hit["at"])
    if op == "apply":
        a = e["action"]
        s["meter"]["effects"] += 1000 * (s["spent"] - before)
        if a == "collect" and g["bridge"] == s["cut"] and e["kind"] != "loaded":
            raise ValueError("Renewable source assumption failed")
        if a == "service":
            g["drive"] = 12
        elif a in world.DELTAS:
            g["drive"] = max(0, g["drive"] - 1)
        elif a == "collect" and g["home"] == s["cell"]:
            g["harvest"] = s["cut"] - 1
    if sum(s["meter"].values()) != 1000*s["spent"] or sum(g["families"].values()) != s["incidents"]:
        raise ValueError("Conformance ledger mismatch")
    return e


class Governed(boundary.Boundary):
    config_type = Config
    origin = staticmethod(origin)
    transition = staticmethod(transition)
