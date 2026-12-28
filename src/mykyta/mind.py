"""Public-only learner. No world imports or access to evaluator records."""
import hashlib

from .explorer import propose as baseline


def empty():
    return dict(tables={}, loss={}, forecast=None, evaluated=0, last=None,
                age=0, moves=0, assignment=None, completed=0, advised=0,
                altered=0, explorations=0, opportunity=0, skipped=0)


def counts(memory, key):
    return memory["tables"].get(key, [0, 0])


def estimate(memory, key):
    hits, n = counts(memory, key)
    return (hits + 1) / (n + 2)


def record(memory, key, observed):
    hits, n = counts(memory, key)
    memory["tables"][key] = [hits + int(observed), n + 1]


def repeat(v):
    t = v["trials"].get(str(v["cell"]))
    return bool(t and t["hits"] and v["cut"] - t["at"] == 1)


def context(v):
    return "repeat" if repeat(v) else "ordinary"


def wear_key(memory):
    return f"low/{min(4, memory['moves'] // 3)}/{min(5, memory['age'] // 5)}"


def scores(v, memory):
    keys = [context(v) + "/" + str(v["signal"]), wear_key(memory),
            "clear/service", "clear/wait"]
    return {key: [estimate(memory, key), counts(memory, key)[1]] for key in keys}


def plan(v, memory, mode, stream):
    base = baseline(v)["action"]
    if mode == "masked":
        return baseline(v | {"trials": {}})["action"], "masked"
    if mode == "original":
        return base, "original"
    if memory["assignment"]:
        return "scan", "followup"
    reading = v["reading"]
    if reading and reading["low"] and v["stock"] >= 14:
        # One independent allocation per trial. A control waits once only.
        if memory["last"] and memory["last"]["reason"] == "followup":
            return base, "recovery"
        trial = str(stream) + "/" + str(memory["completed"])
        bit = hashlib.sha256(trial.encode()).digest()[0] % 2
        return ("service" if bit else "wait"), "trial"
    if not reading and not v["warning"] and v["stock"] >= 2 and repeat(v):
        key = "repeat/" + str(v["signal"])
        if counts(memory, key)[1] < 4 or memory["opportunity"] % 7 == 6:
            return "collect", "explore"
        if mode == "active" and estimate(memory, key) >= 0.60:
            return "collect", "forecast"
    # A learned low-risk estimate can defer a warning check for one cycle.
    key = wear_key(memory)
    if (mode == "active" and base == "scan" and counts(memory, key)[1] >= 4
            and estimate(memory, key) <= 0.2 and memory["age"] % 2 == 0):
        return "wait", "defer"
    return base, "baseline"


def propose(packet):
    v, memory = packet["observation"], packet["memory"]
    action, _ = plan(v, memory, packet["mode"], packet["stream"])
    return {k: v[k] for k in ("run", "cut", "job")} | {"action": action}


def seal(v, memory, mode, stream, action):
    suggested, reason = plan(v, memory, mode, stream)
    if suggested != action:
        reason = "external"
    base = baseline(v)["action"]
    if not v["reading"] and not v["warning"] and v["stock"] >= 2 and repeat(v):
        memory["opportunity"] += 1
    memory["advised"] += int(reason in ("forecast", "defer"))
    memory["altered"] += int(reason in ("forecast", "defer") and action != base)
    memory["explorations"] += int(reason == "explore")
    prior = memory["assignment"]
    if reason == "trial":
        memory["assignment"] = action
    elif reason != "followup":
        memory["assignment"] = None
    targets = {"move": "move/" + action, "warning": "warning/" + str(int(v["warning"])) + "/" + action}
    if action == "collect":
        targets["loaded"] = context(v) + "/" + str(v["signal"])
    if action == "scan":
        targets["low"] = wear_key(memory)
        if reason == "followup":
            targets["clear"] = "clear/" + prior
    f = dict(cut=v["cut"], cell=v["cell"], hits=v["trials"].get(str(v["cell"]), {}).get("hits", 0),
             action=action, base=base, reason=reason, candidates=scores(v, memory),
             targets={name: [key, estimate(memory, key), estimate(memory, "prior/" + name)]
                      for name, key in targets.items()})
    memory["forecast"] = f
    return f


def learn(memory, v):
    f = memory["forecast"]
    if not f:
        return
    if f["cut"] + 1 != v["cut"]:
        memory.update(forecast=None, assignment=None)
        memory["skipped"] += 1
        return
    moved = v["cell"] != f["cell"]
    outcomes = {"move": moved, "warning": v["warning"]}
    if "loaded" in f["targets"]:
        outcomes["loaded"] = v["trials"][str(f["cell"])]["hits"] > f["hits"]
    if "low" in f["targets"]:
        outcomes["low"] = v["reading"]["low"]
    if "clear" in f["targets"]:
        outcomes["clear"] = not outcomes["low"]
        memory["assignment"] = None
        memory["completed"] += 1
    for name, outcome in outcomes.items():
        key, pred, prior = f["targets"][name]
        record(memory, key, outcome)
        record(memory, "prior/" + name, outcome)
        losses = memory["loss"].setdefault(name, [0.0, 0.0, 0])
        losses[0] += (pred - outcome) ** 2
        losses[1] += (prior - outcome) ** 2
        losses[2] += 1
    if f["action"] == "service":
        memory.update(age=0, moves=0)
    else:
        memory["age"] += 1
        memory["moves"] += int(moved)
    memory.update(forecast=None, evaluated=memory["evaluated"] + 1,
                  last=dict(reason=f["reason"], cut=f["cut"], outcomes=outcomes,
                            targets=f["targets"], action=f["action"]))
