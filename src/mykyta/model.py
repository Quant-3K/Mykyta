"""Deterministic Stage 1 rules. No I/O, ambient randomness or wall clock."""
from dataclasses import asdict, dataclass
import hashlib
import json
import re


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(value):
    return hashlib.sha256(encode(value).encode()).hexdigest()


@dataclass(frozen=True)
class Manifest:
    run: str = "BENCH-001"
    stock: int = 12
    fee: int = 3
    payment: int = 7
    delay: int = 2
    fault: str = "beacon"
    schema: int = 1

    def __post_init__(self):
        if not re.fullmatch(r"BENCH-[A-Za-z0-9-]{1,40}", self.run):
            raise ValueError("Only bench identities allowed")
        for n in (self.stock, self.fee, self.payment, self.delay, self.schema):
            if type(n) is not int or not 1 <= n <= 1000000:
                raise ValueError("Positive bounded integer quanta required")
        if self.schema != 1 or self.fault not in ("beacon", "sensor"):
            raise ValueError("Unsupported schema or fault")


@dataclass(frozen=True)
class Observation:
    run: str
    cut: int
    stock: int
    job: str
    signal: int


@dataclass(frozen=True)
class Proposal:
    run: str
    cut: int
    job: str
    action: str

    @classmethod
    def parse(cls, body):
        if type(body) is not dict or set(body) != set(cls.__annotations__):
            raise ValueError("Unexpected proposal fields")
        if type(body["cut"]) is not int or any(
            type(body[k]) is not str or len(body[k]) > 64
            for k in ("run", "job", "action")
        ):
            raise ValueError("Malformed proposal")
        return cls(**body)


def initial(m):
    return dict(cut=0, stock=m.stock, phase="opening", reserved=0, claim=None,
                pending=[], delivered=0, paid=0, spent=0, drift=0, incidents=0,
                sensor=int(m.fault == "sensor"), beacon=int(m.fault == "beacon"))


def observe(m, s):
    if s["phase"] != "ready":
        raise ValueError("No open decision")
    # Different private causes intentionally produce the same public signal.
    signal = (s["sensor"] + s["beacon"] + s["drift"]) % 3
    return Observation(m.run, s["cut"], s["stock"], f"job-{s['cut']}", signal)


def charge(s, amount):
    if s["stock"] < amount:
        raise ValueError("Insufficient opening stock")
    s["stock"] -= amount
    s["spent"] += amount


def advance(m, s, command):
    """One durable boundary. State belongs to the caller's private transaction."""
    op = command["op"]
    if op == "open" and s["phase"] == "opening":
        due = [r for r in s["pending"] if r["due"] == s["cut"]]
        s["pending"] = [r for r in s["pending"] if r["due"] > s["cut"]]
        s["stock"] += len(due) * m.payment
        s["paid"] += len(due)
        if s["stock"] == 0:
            s["phase"] = "blocked" if s["pending"] else "terminal"
        else:
            charge(s, 1)  # bounded sensing and decision cycle
            s["phase"] = "ready"
        event = dict(kind=s["phase"], settled=[r["id"] for r in due])
    elif op == "propose" and s["phase"] == "ready":
        p = Proposal.parse(command["body"])
        view = observe(m, s)
        if (p.run, p.cut, p.job) != (view.run, view.cut, view.job):
            raise ValueError("Stale or wrong target")
        if p.action == "wait":
            result = "wait"
        elif p.action != "deliver":
            result = "unsupported"
        elif s["stock"] < m.fee:
            result = "unaffordable"
        else:
            result = "reserved"
            s["reserved"] = m.fee
            s["claim"] = dict(id=digest(asdict(p)), body=asdict(p))
        if result in ("unsupported", "unaffordable"):
            s["incidents"] += 1
        s["phase"] = "prepared"
        event = dict(kind=result, claim=s["claim"])
    elif op == "apply" and s["phase"] in ("prepared", "blocked"):
        claim = s["claim"]
        if command["claim"] != (claim["id"] if claim else None):
            raise ValueError("Wrong claim")
        if claim:
            expected = Proposal(m.run, s["cut"], f"job-{s['cut']}", "deliver")
            if claim["body"] != asdict(expected) or s["reserved"] != m.fee:
                raise ValueError("Altered effect")
            charge(s, m.fee)
            s["delivered"] += 1
            s["pending"].append(dict(id=claim["id"], due=s["cut"] + m.delay))
        # Autonomous drift continues on a refusal, wait or unfunded cycle.
        s.update(cut=s["cut"] + 1, drift=(s["drift"] + 1) % 3,
                 phase="opening", reserved=0, claim=None)
        event = dict(kind="delivered" if claim else "idle", claim=command["claim"])
    else:
        raise ValueError("Command out of order")
    if (s["stock"] < s["reserved"] or
            s["stock"] + s["spent"] != m.stock + m.payment * s["paid"] or
            s["paid"] + len(s["pending"]) != s["delivered"]):
        raise RuntimeError("Ledger invariant failed")
    return event
