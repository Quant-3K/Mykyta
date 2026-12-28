"""Stage 3 binding. Private execution still uses Stage 2 admission and effects."""
import hashlib
from dataclasses import asdict, dataclass

from . import mind, world


@dataclass(frozen=True)
class Config:
    seed: int = 17
    stock: int = 64
    capacity: int = 2
    mode: str = "active"
    stream: int = 1
    run: str = "BENCH-REFLECT"
    schema: int = 3

    def __post_init__(self):
        world.WorldConfig(seed=self.seed, stock=self.stock)
        if (type(self.capacity) is not int or self.capacity not in (1, 2)
                or self.mode not in ("active", "shadow", "masked", "original")
                or self.run != "BENCH-REFLECT" or type(self.stream) is not int
                or type(self.schema) is not int or self.schema != 3):
            raise ValueError("Invalid Stage 3 manifest")


@dataclass(frozen=True)
class Packet:
    observation: dict
    memory: dict
    mode: str
    trial_bit: int


def allocation(m, s):
    trial = str(m.stream) + "/" + str(s["memory"]["completed"])
    return hashlib.sha256(trial.encode()).digest()[0] % 2


def project(m, s):
    v = asdict(world.view(m, s))
    if m.mode == "masked":
        v["trials"] = {}
    return Packet(v, s["memory"], m.mode, allocation(m, s))


def origin(m):
    s = world.origin(m)
    s["deposits"] = [min(x, m.capacity) for x in s["deposits"]]
    s["memory"] = mind.empty()
    return s


def transition(m, s, cmd, **binding):
    op = cmd["op"]
    v = asdict(world.view(m, s)) if op == "propose" and s["phase"] == "ready" else None
    event = world.transition(m, s, cmd, **binding)
    memory = s["memory"]
    if op == "open" and s["phase"] == "ready":
        mind.learn(memory, asdict(world.view(m, s)))
    if op == "propose" and event["kind"] == "reserved":
        event["prediction"] = mind.seal(v, memory, m.mode, allocation(m, s), cmd["body"]["action"])
    return event


class Reflect(world.World):
    config_type = Config
    origin = staticmethod(origin)
    transition = staticmethod(transition)
    project = staticmethod(project)
