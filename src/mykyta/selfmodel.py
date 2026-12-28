"""Independent history profile for prospective self-intervention estimates."""
from dataclasses import dataclass, asdict, field
from functools import lru_cache
from pathlib import Path
from . import uncertainty as base, causal
from .model import digest


@lru_cache(maxsize=1)
def build():
    return digest([base.build()] + [Path(__file__).with_name(n+".py").read_text(encoding="utf8")
                                    for n in ("causal","selfmodel")])


@dataclass(frozen=True)
class Config(base.Config):
    schema: int = 6
    run: str = "BENCH-CAUSAL"
    rule: str = "value"
    revision: str = field(default_factory=build)

    def __post_init__(self):
        if (type(self.schema) is not int or self.schema != 6 or self.run != "BENCH-CAUSAL"
                or self.rule != "value" or self.revision != build()):
            raise ValueError("Unsupported profile 6")
        base.Config(**{k:v for k,v in asdict(self).items()
                       if k not in ("schema","rule","revision","run")})


@dataclass(frozen=True)
class Packet(base.Packet):
    self_model: dict


def origin(m):
    s = base.origin(m)
    s["self_model"] = causal.empty()
    return s


def project(m,s):
    return Packet(**vars(base.project(m,s)), self_model=dict(counts=s["self_model"]["counts"]))


def transition(m,s,cmd):
    op, t, mem = cmd["op"], s["cut"], s["self_model"]
    if op == "propose":
        p = asdict(project(m,s))
        plan = causal.plan(p)
        expected = causal.propose(p,plan)
        prev = s["guard"]["external"]
    if op == "apply" and s["claim"]:
        f = mem["pending"]
        if not f or (f["cut"],f["action"],f["claim"]) != (
                t,s["claim"]["body"]["action"],cmd["claim"]):
            raise ValueError("Forecast binding mismatch")
    e = base.transition(m,s,cmd)
    if op == "propose":
        different = expected != cmd["body"]
        s["guard"]["external"] = prev + int(different)
        d = e["decision"]
        d.update(expected=expected["action"], different=different)
        s["guard"]["last"] = d
        a = d["selected"]
        prior = p["health"][a[-1]] if a.startswith("service/") else None
        mem["pending"] = dict(**plan, action=a, prior=prior, claim=s["claim"]["id"])
        e["forecast"] = mem["pending"].copy()
    elif op == "apply" and cmd["claim"] is None:
        mem["unfunded_cut"] = t
    elif op == "open" and t:
        if mem.pop("unfunded_cut", None) == t-1:
            return e  # No decision at the last cut to score.
        if s["phase"] == "ready":
            public = project(m,s)
            causal.observe(mem,t,public.health,public.leak)
        elif mem["pending"]:
            mem["censored"] += 1
            mem["pending"] = None
    return e


class Causal(base.Uncertainty):
    config_type = Config
    origin = staticmethod(origin)
    project = staticmethod(project)
    transition = staticmethod(transition)
