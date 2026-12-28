"""Stage 4 simulator and evidence binding. Private roles stay out of Packet."""
from dataclasses import asdict, dataclass
from random import Random

from . import individuate, reflect

PORTS = tuple("ABCDE")
PRICES = {"assemble": 8} | {"probe/" + p: 1 for p in PORTS} | {
    "maintain/" + p: 4 for p in PORTS}


@dataclass(frozen=True)
class Config:
    seed: int = 201
    stock: int = 100
    capacity: int = 2
    mode: str = "active"
    stream: int = 1
    run: str = "BENCH-BOUNDARY"
    schema: int = 4
    policy: str = "adaptive"
    switch: bool = True
    twin: int = 0
    layout: int = 0

    def __post_init__(self):
        reflect.Config(seed=self.seed, stock=self.stock, capacity=self.capacity,
                       mode=self.mode, stream=self.stream)
        if (self.run != "BENCH-BOUNDARY" or type(self.schema) is not int or self.schema != 4
                or self.policy not in ("adaptive", "frozen", "none", "blanket", "absent")
                or type(self.switch) is not bool or type(self.layout) is not int
                or type(self.twin) is not int or self.twin not in (0, 1)):
            raise ValueError("Invalid boundary profile")


@dataclass(frozen=True)
class Packet(reflect.Packet):
    policy: str
    built: bool
    wear: dict
    beliefs: dict
    last_probe: int


def origin(m):
    state = reflect.origin(m)
    roles = list(PORTS)
    Random(1000003 * m.seed + m.layout).shuffle(roles)
    state["network"] = dict(roles=roles, built=False, life={p: 0 for p in PORTS},
                            paid=0, pending=0, packets=0, probes=0, upkeep=0,
                            last_probe=-3, receipt=None, beliefs=individuate.empty(PORTS))
    return state


def project(m, s):
    net = s["network"]
    return Packet(**asdict(reflect.project(m, s)), policy=m.policy, built=net["built"],
                  wear={k: net["built"] and v <= 6 for k, v in net["life"].items()},
                  beliefs=net["beliefs"], last_probe=net["last_probe"])


def route(m, net, cut):
    return net["roles"][int(m.switch and cut >= 90)]


def transmit(m, net, cut, muted=None):
    """Same path for production packets and both sides of a paid contrast."""
    active = route(m, net, cut)
    clock = net["roles"][2]
    supplier = net["roles"][3 + m.twin]
    return (net["built"] and net["life"][active] > 0
            and muted not in (active, clock, supplier))


def command(net, port, value):
    # Only writable ports accept a change in charge.
    if port in net["roles"][:2]:
        net["life"][port] = value


def compare(m, net, cut, port):
    # Independent actuator echo and diagnostic suspension capabilities.
    copy = net | {"life": net["life"].copy()}
    command(copy, port, 0)
    low = copy["life"][port]
    command(copy, port, 52)
    echo = low != copy["life"][port]
    baseline = transmit(m, net, cut)
    muted = None if port in net["roles"][3:] else transmit(m, net, cut, port)
    return dict(kind="probe", port=port, echo=echo, baseline=baseline, muted=muted)


def apply_network(m, net, cut, action):
    if action == "assemble":
        net["built"] = True
        net["life"].update({port: 52 for port in PORTS})
    elif action and action.startswith("probe/"):
        net["receipt"] = compare(m, net, cut, action[-1])
        net["last_probe"] = cut
        net["probes"] += 1
    elif action and action.startswith("maintain/"):
        port = action[-1]
        command(net, port, 52)
        net["upkeep"] += 1
        net["receipt"] = dict(kind="maintain", port=port)
    if cut % 2 == 0 and transmit(m, net, cut):
        net["packets"] += 1
        net["pending"] = 2
    if net["built"]:
        active = route(m, net, cut)
        net["life"][active] = max(0, net["life"][active] - 1)


def transition(m, s, cmd):
    net = s["network"]
    cut = s["cut"]
    if cmd["op"] == "open" and s["phase"] == "opening":
        s["stock"] += net["pending"]
        net["paid"] += net["pending"]
        net["pending"] = 0
    extras = {k: v for k, v in PRICES.items() if (k == "assemble") != net["built"]}
    event = reflect.transition(m, s, cmd, extras=extras, other_income=net["paid"])
    if cmd["op"] == "open" and s["phase"] == "ready":
        individuate.learn(net["beliefs"], net["receipt"])
        net["receipt"] = None
    if cmd["op"] == "apply":
        action = event["action"]
        apply_network(m, net, cut, action)
        if action in PRICES:
            event["kind"] = s["last"] = action.split("/")[0]
        event["packets"] = net["packets"]
    if net["paid"] + net["pending"] != 2 * net["packets"]:
        raise RuntimeError("Packet settlement divergence")
    return event


class Boundary(reflect.Reflect):
    config_type = Config
    origin = staticmethod(origin)
    transition = staticmethod(transition)
    project = staticmethod(project)
