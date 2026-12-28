"""Profile 65. Reuse Stage 6 binding, observation, guard and settlement."""
from dataclasses import asdict, dataclass, field
from functools import lru_cache
from pathlib import Path
from . import selfmodel as base, exploration
from .model import digest


@lru_cache(maxsize=1)
def build():
    return digest([base.build()] + [Path(__file__).with_name(n+".py").read_text(encoding="utf8")
                                    for n in ("exploration","contingent")])


@dataclass(frozen=True)
class Config(base.Config):
    schema: int = 65
    run: str = "BENCH-EXPLORATION"
    rule: str = "contingent"
    fee: int = 3
    revision: str = field(default_factory=build)

    def __post_init__(self):
        if (type(self.schema) is not int or self.schema != 65 or self.run != "BENCH-EXPLORATION"
                or self.rule not in ("contingent","fixed") or self.revision != build()):
            raise ValueError("Unsupported profile 65")
        base.Config(**{k:v for k,v in asdict(self).items()
                       if k not in ("schema","rule","revision","run")})


def origin(m):
    s = base.origin(m)
    s["exploration"] = dict(proposed=0, admitted=0, distinct=0, last=None, recent=None)
    return s


def transition(m,s,cmd):
    if cmd["op"] != "propose":
        return base.transition(m,s,cmd)
    expected,rec = exploration.decide(asdict(base.project(m,s)))
    previous = s["guard"]["external"]
    e = base.transition(m,s,cmd)
    d = e["decision"]
    different = expected != cmd["body"]
    s["guard"]["external"] = previous + int(different)
    d.update(expected=expected["action"],different=different)
    s["guard"]["last"] = d
    rec.update(cut=s["cut"], selected=d["selected"], expected=d["expected"])
    trace = s["exploration"]
    trace["last"] = rec
    if rec["trial"]:
        trace["recent"] = rec
        trace["proposed"] += 1
        trace["admitted"] += int(not different and d["selected"]==d["expected"])
        trace["distinct"] += int(rec["trial"]!=rec["fixed"])
    f = s["self_model"]["pending"]
    f["choice"] = "service/"+rec["trial"] if rec["trial"] else rec["inherited"]
    e["forecast"] = f.copy()
    e["exploration"] = rec
    return e


class Contingent(base.Causal):
    config_type = Config
    origin = staticmethod(origin)
    transition = staticmethod(transition)
