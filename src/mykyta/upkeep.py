"""Stage 5 public policy. No access to the simulator, seeds or scoring."""
from . import individuate


def empty():
    return dict(role=None, first=None, cursor=0, evidence=0, changes=0, withdrawals=0,
                previous=None, last_test=None)


def learn(memory, health, leak, receipt, cut):
    # Only a completed adjacent intervention may support a hypothesis.
    if memory["role"] and leak and health[memory["role"]] > 0:
        memory.update(role=None, withdrawals=memory["withdrawals"] + 1)
    if not receipt or receipt["at"] + 1 != cut:
        return
    target = receipt["target"]
    ports = sorted(health)
    memory["cursor"] = (ports.index(target) + 1) % len(ports)
    if not receipt["before"]:
        return
    supported = not leak and health[target] > 0
    memory["last_test"] = dict(cut=cut, target=target, supported=supported)
    if supported:
        if memory["previous"] not in (None, target):
            memory["changes"] += 1
        memory.update(role=target, first=memory["first"] or target, previous=target,
                      evidence=memory["evidence"] + 1)
    elif memory["role"] == target:
        memory.update(role=None, withdrawals=memory["withdrawals"] + 1)


def choose(packet):
    h = packet["health"]
    m = packet["experience"]
    rule = packet["rule"]
    if packet["observation"]["stock"] < 4:
        return None
    ports = sorted(h)
    if rule == "blanket":
        return min(ports, key=h.get) if min(h.values()) <= 3 else None
    role = m["first"] if rule == "frozen" else m["role"]
    if rule != "direct" and role:
        return role if h[role] <= 3 else None
    if packet["leak"]:
        order = ports[m["cursor"]:] + ports[:m["cursor"]]
        return next((p for p in order if h[p] == 0), None)
    return None


def propose(packet):
    target = choose(packet)
    if target is None:
        return individuate.propose(packet)
    v = packet["observation"]
    return dict(run=v["run"], cut=v["cut"], job=v["job"], action="service/" + target)
