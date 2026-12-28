"""Stage 2 spatial bench. Only View crosses the proposal boundary."""
from dataclasses import asdict, dataclass
from random import Random

from .model import Proposal, charge, digest
from .store import Bench

SIZE = 5
COST = {"north": 1, "south": 1, "west": 1, "east": 1,
        "scan": 1, "service": 4, "collect": 2, "wait": 0}
DELTAS = {"north": -SIZE, "south": SIZE, "east": 1, "west": -1}


@dataclass(frozen=True)
class WorldConfig:
    seed: int = 17
    stock: int = 64
    run: str = "BENCH-WORLD"
    schema: int = 2

    def __post_init__(self):
        if self.run != "BENCH-WORLD" or type(self.schema) is not int or self.schema != 2:
            raise ValueError("Stage 2 bench only")
        for n in (self.seed, self.stock):
            if type(n) is not int or not 1 <= n <= 1000000:
                raise ValueError("Invalid initial condition")


@dataclass(frozen=True)
class View:
    run: str
    cut: int
    job: str
    stock: int
    cell: int
    exits: dict
    signal: int
    warning: bool
    reading: dict | None
    visits: dict
    trials: dict


def origin(m):
    rng = Random(m.seed)
    sources = rng.sample(range(25), 8)
    return dict(cut=0, phase="opening", stock=m.stock, spent=0, earned=0,
                claim=None, reserved=0, incidents=0, cell=12, drive=12, optics=14,
                deposits=[2 if i in sources else 0 for i in range(25)],
                sources=sources, weather=0, visits={"12": 1}, trials={},
                pending=[], reading=None, collected=0, repairs=0, scans=0,
                moves=0, failed=0, last="origin")


def exits(cell):
    return {a: cell + d for a, d in DELTAS.items() if 0 <= cell + d < 25
            and (abs(d) == SIZE or cell // SIZE == (cell + d) // SIZE)}


def signal(s):
    interference = (s["weather"] == 2 or s["optics"] <= 3)
    return int(bool(s["deposits"][s["cell"]])) ^ int(interference)


def warning(s):
    return min(s["drive"], s["optics"]) <= 3 or s["weather"] == 2


def view(m, s):
    if s["phase"] != "ready":
        raise ValueError("No paid observation")
    return View(m.run, s["cut"], f"cell-{s['cell']}", s["stock"], s["cell"],
                exits(s["cell"]), signal(s), warning(s), s["reading"],
                s["visits"], s["trials"])


def effect(s, action):
    cell = s["cell"]
    if action in DELTAS:
        if not s["drive"]:
            return "stalled"
        s["cell"] = exits(cell)[action]
        s["drive"] -= 1
        s["moves"] += 1
        key = str(s["cell"])
        s["visits"][key] = s["visits"].get(key, 0) + 1
        return "moved"
    if action == "collect":
        if not s["deposits"][cell]:
            return "empty"
        s["deposits"][cell] -= 1
        s["pending"].append({"due": s["cut"] + 2, "id": s["claim"]["id"]})
        s["collected"] += 1
        return "loaded"
    if action == "service":
        s["drive"], s["optics"] = 12, 14
        s["repairs"] += 1
        return "serviced"
    if action == "scan":
        s["scans"] += 1
        s["reading"] = {"present": bool(s["deposits"][cell]),
                        "low": min(s["drive"], s["optics"]) <= 3}
        return "sampled"
    return "waited"


def tick(m, s, action):
    key = str(s["cell"])
    s["reading"] = None
    outcome = effect(s, action) if action else "idle"
    if outcome in ("empty", "stalled"):
        s["failed"] += 1
    if action == "collect":
        entry = s["trials"].setdefault(key, {"hits": 0, "misses": 0, "at": 0})
        entry["hits" if outcome == "loaded" else "misses"] += 1
        entry["at"] = s["cut"]
    s["cut"] += 1
    s["weather"] = (s["cut"] // 4) % 3
    if s["cut"] % 2 == 0:
        s["optics"] = max(0, s["optics"] - 1)
    for cell in s["sources"]:
        if (s["cut"] + cell + m.seed) % 9 == 0:
            s["deposits"][cell] = min(getattr(m, 'capacity', 2), s["deposits"][cell] + 1)
    s.update(last=outcome, reserved=0, claim=None, phase="opening")
    return outcome


def transition(m, s, cmd, *, extras=None, other_income=0):
    prices = COST if extras is None else COST | extras
    op = cmd["op"]
    if op == "open" and s["phase"] == "opening":
        due = [r for r in s["pending"] if r["due"] == s["cut"]]
        s["pending"] = [r for r in s["pending"] if r["due"] > s["cut"]]
        s["stock"] += 12 * len(due)
        s["earned"] += 12 * len(due)
        if s["stock"]:
            charge(s, 1)
            s["phase"] = "ready"
        else:
            s["phase"] = "blocked" if s["pending"] else "terminal"
        event = dict(kind=s["phase"], settled=[r["id"] for r in due])
    elif op == "propose" and s["phase"] == "ready":
        p = Proposal.parse(cmd["body"])
        v = view(m, s)
        if (p.run, p.cut, p.job) != (v.run, v.cut, v.job):
            raise ValueError("Stale public binding")
        a = p.action
        if a not in prices or (a in DELTAS and a not in v.exits):
            result = "invalid"
        elif prices[a] > s["stock"]:
            result = "unaffordable"
        else:
            result = "reserved"
            s["reserved"] = prices[a]
            s["claim"] = dict(id=digest(asdict(p)), body=asdict(p))
        if result != "reserved":
            s["incidents"] += 1
        s["phase"] = "prepared"
        event = dict(kind=result, claim=s["claim"])
    elif op == "apply" and s["phase"] in ("prepared", "blocked"):
        claim = s["claim"]
        if cmd["claim"] != (claim["id"] if claim else None):
            raise ValueError("Wrong claim")
        action = None
        if claim:
            action = claim["body"]["action"]
            expected = Proposal(m.run, s["cut"], f"cell-{s['cell']}", action)
            if (asdict(expected) != claim["body"] or digest(claim["body"]) != claim["id"]
                    or s["reserved"] != prices[action]):
                raise ValueError("Changed binding")
            charge(s, s["reserved"])
        basic = action if action in COST else None
        event = dict(kind=tick(m, s, basic), action=action, claim=cmd["claim"])
    else:
        raise ValueError("Wrong phase")
    if (s["stock"] < s["reserved"] or s["stock"] + s["spent"] != m.stock + s["earned"] + other_income
            or 12 * (s["collected"] - len(s["pending"])) != s["earned"]):
        raise RuntimeError("Accounting divergence")
    return event


class World(Bench):
    config_type = WorldConfig
    origin = staticmethod(origin)
    transition = staticmethod(transition)
    project = staticmethod(view)
