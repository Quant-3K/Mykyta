"""Frozen paired Stage 3 panel. No filesystem or simulator labels in the policy."""
from dataclasses import asdict
from statistics import mean

from .mind import propose
from .reflect import Config, origin, project, transition


def run(seed, capacity, mode):
    m = Config(seed=seed, capacity=capacity, mode="original" if mode == "simple" else mode, stream=seed + 5000)
    s = origin(m)
    while s["cut"] < 200:
        transition(m, s, {"op": "open"})
        if s["phase"] == "terminal":
            break
        if s["phase"] == "ready":
            packet = asdict(project(m, s))
            body = propose(packet)
            if mode == "simple":
                v = packet["observation"]
                t = v["trials"].get(str(v["cell"]))
                if (not v["warning"] and v["signal"] and v["stock"] >= 2
                        and t and t["hits"] and t["at"] == v["cut"] - 1):
                    body["action"] = "collect"
            transition(m, s, {"op": "propose", "body": body})
        transition(m, s, {"op": "apply", "claim": s["claim"]["id"] if s["claim"] else None})
    mem = s["memory"]
    return [s["stock"], s["cut"], s["collected"], s["failed"], mem["altered"],
            mem["completed"], mem["evaluated"], int(bool(mem["forecast"])) + mem["skipped"],
            *mem["tables"].get("clear/service", [0, 0]), *mem["tables"].get("clear/wait", [0, 0]),
            *mem["loss"].get("loaded", [0, 0, 0]), *mem["loss"].get("low", [0, 0, 0])]


if __name__ == "__main__":
    for cap in (2, 1):
        groups = {}
        for mode in ("original", "masked", "shadow", "active", "simple"):
            rows = [run(seed, cap, mode) for seed in range(101, 113)]
            groups[mode] = [row[0] for row in rows]
            print("PANEL", cap, mode, groups[mode], [round(sum(x), 4) for x in zip(*rows)])
        for mode in ("shadow", "original", "simple"):
            deltas = [a - b for a, b in zip(groups["active"], groups[mode])]
            print("DELTA", cap, mode, round(mean(deltas), 3), sum(d > 0 for d in deltas))
