"""Profile 7. Strategy evidence has no admission authority."""
from dataclasses import dataclass, asdict, field
from functools import lru_cache
from pathlib import Path
from . import selfmodel as base, contingent, strategy, uncertainty
from .model import digest


@lru_cache(maxsize=1)
def build():
    return digest([contingent.build()] + [Path(__file__).with_name(n+".py").read_text(encoding="utf8")
                                         for n in ("strategy","reflection7")])


@dataclass(frozen=True)
class Config(contingent.Config):
    schema: int = 7
    run: str = "BENCH-REFLECTION"
    rule: str = "reflective"
    revision: str = field(default_factory=build)

    def __post_init__(self):
        if (type(self.schema) is not int or self.schema!=7 or self.run!="BENCH-REFLECTION"
                or self.rule not in ("reflective","shadow") or self.revision!=build()):
            raise ValueError("Unsupported profile 7")
        contingent.Config(**{k:v for k,v in asdict(self).items()
                             if k not in ("schema","rule","revision","run")})


@dataclass(frozen=True)
class Packet(base.Packet):
    review: dict | None


def origin(m):
    s = base.origin(m)
    s["strategy"] = strategy.empty()
    return s


def project(m,s):
    return Packet(**vars(base.project(m,s)),review=s["strategy"]["last"])


def transition(m,s,cmd):
    op,t,mem = cmd["op"],s["cut"],s["strategy"]
    if op=="propose":
        p = asdict(project(m,s))
        key = strategy.arm(t,m.rule,p["review"])
        expected = strategy.action(p,key)
        prev = s["guard"]["external"]
        alt = None
        if key=="B" and t%strategy.CYCLE>=strategy.TEST:
            a = strategy.action(p,"A")["action"]
            alt = uncertainty.preview(p["observation"],s["guard"],p["built"],p["health"],a,m.fee)[0]
    e = base.transition(m,s,cmd)
    if op=="open":
        if t%strategy.CYCLE==0:
            mem.update(rows=[],anchor=None,contaminated=False)
        if s["phase"]=="ready":
            strategy.observe(mem,t,s["stock"],s["network"]["packets"])
            if t%strategy.CYCLE==strategy.TEST:
                e["review"] = mem["last"]
        else:
            mem["contaminated"] = True
    if op=="propose":
        different = expected!=cmd["body"]
        s["guard"]["external"] = prev+int(different)
        mem["contaminated"] |= different
        d = e["decision"]
        d.update(expected=expected["action"],different=different,strategy=key)
        s["guard"]["last"] = d
        if alt is not None and not different and alt!=d["selected"]:
            mem["admitted_changes"] += 1
            mem["witness"] = dict(cut=t,A=alt,B=d["selected"])
        f = s["self_model"]["pending"]
        f["choice"] = expected["action"]
        e["forecast"] = f.copy()
    return e


class Reflective(base.Causal):
    config_type = Config
    origin = staticmethod(origin)
    project = staticmethod(project)
    transition = staticmethod(transition)
