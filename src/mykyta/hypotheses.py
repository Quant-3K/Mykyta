"""Public evidence only. MFSR-2 §13, MFSR-4 §8. Never read evaluator state."""
from . import individuate


def empty():
    return dict(candidates=list("XYZ"), role=None, previous=None, changes=0,
                cursor=0, last_test=None, last_check=-10, last_repair=None,
                unknown=0, resolved=0, at=None)


def update(mem, health, leak, record, t):
    # Reopen all hypotheses every cut. The dependency can change silently.
    roles = [k for k in sorted(health) if (health[k] == 0) == leak]
    if record and record["t"] == t and "muted" in record:
        port = record["port"]
        roles = [k for k in roles if (leak or k == port) == record["muted"]]
        mem["last_check"] = t
        mem["last_test"] = dict(cut=t, target=port, muted=record["muted"], leak=leak)
    if not roles:
        raise ValueError("Contradictory evidence")
    role = roles[0] if len(roles) == 1 else None
    mem.update(candidates=roles, role=role, at=t)
    mem["resolved" if role else "unknown"] += 1
    if role:
        if mem["previous"] and role != mem["previous"]:
            mem["changes"] += 1
        mem["previous"] = role
    if record and record["t"] == t and "prior" in record:
        port = record["port"]
        mem["cursor"] = ("XYZ".index(port)+1) % 3
        # Ordinary service differs only in the omission of the auxiliary reset.
        alternatives = {k == port and record["prior"] <= 1 or
                        k != port and health[k] == 0 for k in roles}
        status = ("no_recovery" if leak else "necessary" if alternatives == {True}
                  else "not_necessary" if alternatives == {False} else "unresolved")
        mem["last_repair"] = dict(cut=t, target=port, candidates=roles.copy(), status=status)


def propose(packet):
    v, h, mem = packet["observation"], packet["health"], packet["experience"]
    action = None
    if packet["leak"] and v["stock"] >= 4:
        i = mem["cursor"]
        port = next(k for k in "XYZ"[i:]+"XYZ"[:i] if h[k] == 0)
        action = "service/"+port
    elif mem["role"] and h[mem["role"]] <= 3 and v["stock"] >= 4:
        action = "service/"+mem["role"]
    elif (packet["rule"] == "active" and not packet["leak"] and not mem["role"]
          and v["stock"] >= 1 + packet["fee"] and v["cut"]-mem["last_check"] >= 10):
        pool = mem["candidates"]
        action = "inspect/"+pool[(v["cut"]//10) % len(pool)]
    if not action:
        return individuate.propose(packet)
    return dict(run=v["run"], cut=v["cut"], job=v["job"], action=action)
