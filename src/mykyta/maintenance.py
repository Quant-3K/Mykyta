"""Integrated reserve, public interventions and hidden auxiliary wear. SM 13.4."""
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path
from random import Random

from . import boundary, conformance as base, upkeep
from .model import Proposal, charge, digest


@lru_cache(maxsize=1)
def build():
    return digest([base.build()] + [Path(__file__).with_name(n + ".py").read_text(encoding="utf8")
                                    for n in ("maintenance", "upkeep")])


@dataclass(frozen=True)
class Config(boundary.Config):
    run: str = "BENCH-UPKEEP"
    schema: int = 5
    revision: str = field(default_factory=build)
    rule: str = "adaptive"
    live: bool = True
    rewire: bool = True

    def __post_init__(self):
        if (self.run != "BENCH-UPKEEP" or type(self.schema) is not int or self.schema != 5
                or self.mode != "active" or self.revision != build()
                or self.rule not in ("adaptive", "frozen", "direct", "blanket")
                or type(self.live) is not bool or type(self.rewire) is not bool):
            raise ValueError("Unsupported Stage 5 profile")
        boundary.Config(**{k: v for k, v in asdict(self).items()
                           if k not in ("schema", "run", "revision", "rule", "live", "rewire")})


@dataclass(frozen=True)
class Packet(boundary.Packet):
    health: dict
    leak: bool
    experience: dict
    rule: str


def origin(m):
    s = base.origin(m)
    rng = Random(7919*m.seed + m.layout)
    ports = list("XYZ")
    rng.shuffle(ports)
    s["plant"] = dict(order=ports, switches=[rng.randrange(500, 700), rng.randrange(1400, 1600)],
                      health=dict(X=48, Y=48, Z=48), leak=False, loss=0, attempts=0,
                      receipt=None, experience=upkeep.empty())
    s["meter"]["loss"] = 0
    s["meter"]["upkeep"] = 0
    return s


def project(m, s):
    plant = s["plant"]
    return Packet(**vars(boundary.project(m, s)), health=plant["health"].copy(),
                  leak=plant["leak"], experience=plant["experience"].copy(), rule=m.rule)


def active(m, plant, t):
    return plant["order"][sum(t >= x for x in plant["switches"]) if m.rewire else 0]


def tick(m, s, t, target):
    plant = s["plant"]
    health = plant["health"]
    plant["receipt"] = None
    if target:
        plant["attempts"] += 1
        plant["receipt"] = dict(target=target, before=plant["leak"], at=t)
        if m.live:
            health[target] = 48
    for k in health:
        health[k] = max(0, health[k] - 1)
    plant["leak"] = health[active(m, plant, t)] == 0
    lost = min(2, s["stock"]) if plant["leak"] else 0
    charge(s, lost)
    plant["loss"] += lost
    s["meter"]["loss"] += 1000*lost
    return lost


def transition(m, s, cmd):
    t, op, g, plant = s["cut"], cmd["op"], s["guard"], s["plant"]
    target = None
    if op == "propose":
        p = Proposal.parse(cmd["body"])
        expected = upkeep.propose(asdict(project(m, s)))
        count = g["external"]
        if p.action in ("service/X", "service/Y", "service/Z"):
            target = p.action[-1]
            cmd = dict(op=op, body=cmd["body"] | dict(action="service"))
    if op == "apply" and s["claim"] and "target" in s["claim"]:
        claim = s["claim"]
        target = claim["target"]
        if (target not in ("X", "Y", "Z") or claim["body"]["action"] != "service"
                or cmd["claim"] != claim["id"] or claim["id"] != digest([claim["body"], target])):
            raise ValueError("Wrong auxiliary binding")
        s["claim"] = dict(body=claim["body"], id=digest(claim["body"]))
        cmd = dict(op=op, claim=s["claim"]["id"])
    e = base.transition(m, s, cmd)
    if op == "open" and s["phase"] == "ready":
        upkeep.learn(plant["experience"], plant["health"], plant["leak"], plant["receipt"], t)
        plant["receipt"] = None
        # 50 milliunits reallocated inside the already paid opening.
        s["meter"]["plan"] -= 50
        s["meter"]["upkeep"] += 50
        e["tariff"]["plan"] -= 50
        e["tariff"]["upkeep"] = 50
    if op == "propose":
        d = e["decision"]
        if target and d["issue"] is None:
            claim = s["claim"]
            claim.update(target=target, id=digest([claim["body"], target]))
            d["selected"] = p.action
        different = expected != asdict(p)
        g["external"] = count + int(different)
        # A new environmental loss invalidates unconditional renewal in profile 46.
        d.update(nominal=d["coverage"], coverage="conditional", proposed=p.action,
                 expected=expected["action"], different=different)
        g["coverage"] = "conditional"
        g["last"] = d
    if op == "apply":
        if target:
            e.update(action="service/" + target, claim=claim["id"])
        e["loss"] = tick(m, s, t, target)
    if sum(s["meter"].values()) != 1000*s["spent"] or (
            s["stock"] + s["spent"] != m.stock + s["earned"] + s["network"]["paid"]):
        raise ValueError("Stage 5 budget divergence")
    return e


class Maintenance(base.Governed):
    config_type = Config
    origin = staticmethod(origin)
    project = staticmethod(project)
    transition = staticmethod(transition)
