"""Public-only evidence revision and tool use. No simulator imports."""
from . import mind


def empty(ports):
    return {port: {"command": None, "command_n": 0, "needed": None,
                   "needed_n": 0, "first": None, "tested": 0,
                   "revisions": 0, "upkeep": 0} for port in ports}


def verdict(row, field="needed"):
    return row[field] if row[field + "_n"] >= 2 else None


def update(row, field, observation):
    if observation is None:
        return
    n = field + "_n"
    if row[field] != observation:
        if row[n] >= 2:
            row["revisions"] += 1
        row[field] = observation
        row[n] = 0
    row[n] += 1


def learn(beliefs, receipt):
    if not receipt:
        return
    row = beliefs[receipt["port"]]
    if receipt["kind"] == "maintain":
        row["upkeep"] += 1
        return
    row["tested"] += 1
    update(row, "command", receipt["echo"])
    if receipt["baseline"] and receipt["muted"] is not None:
        update(row, "needed", not receipt["muted"])
    if row["first"] is None:
        row["first"] = verdict(row)


def choose(packet):
    v = packet["observation"]
    stock = v["stock"]
    mode = packet["policy"]
    if mode == "absent" or packet["memory"]["assignment"]:
        return None
    if not packet["built"]:
        return "assemble" if stock >= 20 else None
    beliefs = packet["beliefs"]
    if stock >= 6:
        for port in sorted(beliefs):
            row = beliefs[port]
            selected = row["first"] if mode == "frozen" else verdict(row)
            if mode == "blanket":
                selected = True
            if (mode != "none" and selected and packet["wear"][port]
                    and verdict(row, "command") is True):
                return "maintain/" + port
    if stock >= 5 and v["cut"] - packet["last_probe"] >= 3:
        port = min(sorted(beliefs), key=lambda key: beliefs[key]["tested"])
        return "probe/" + port
    return None


def propose(packet):
    action = choose(packet)
    if action is None:
        return mind.propose(packet)
    v = packet["observation"]
    return {k: v[k] for k in ("run", "cut", "job")} | {"action": action}
