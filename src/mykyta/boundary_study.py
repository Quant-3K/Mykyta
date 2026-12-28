"""Predeclared service study. Private scoring never enters the learner."""
from dataclasses import asdict
from .boundary import Config, origin, project, transition, route
from .individuate import propose, verdict


def score(m, net, cut):
    required = {route(m, net, cut), net["roles"][2]}
    rows = net["beliefs"]
    correct = sum(verdict(rows[p]) is (p in required) for p in net["roles"][:3])
    unknown = sum(verdict(rows[p]) is None for p in net["roles"][3:])
    return correct, unknown


def run(seed, switch, policy):
    m = Config(seed=seed, stream=seed+77, switch=switch, policy=policy)
    s = origin(m)
    net = s["network"]
    pre = 0
    delay = None
    while s["cut"] < 180:
        transition(m, s, {"op": "open"})
        if s["phase"] == "terminal":
            break
        if s["cut"] == 89:
            pre = score(m, net, 89)[0]
        if switch and s["cut"] >= 90 and delay is None and score(m, net, s["cut"])[0] == 3:
            delay = s["cut"] - 90
        if s["phase"] == "ready":
            p = propose(asdict(project(m, s)))
            transition(m, s, {"op": "propose", "body": p})
        transition(m, s, {"op": "apply", "claim": s["claim"]["id"] if s["claim"] else None})
    post, unknown = score(m, net, 179)
    return [net["packets"], s["stock"], s["cut"], net["upkeep"]*4,
            net["probes"], pre, post, unknown, delay]


if __name__ == "__main__":
    for switch in (False, True):
        groups = {}
        for policy in ("adaptive", "frozen", "none", "blanket", "absent"):
            rows = [run(seed, switch, policy) for seed in range(201, 213)]
            groups[policy] = [r[0] for r in rows]
            print("BOUNDARY", int(switch), policy, groups[policy],
                  [sum(col) for col in list(zip(*rows))[:-1]], [r[-1] for r in rows])
        for policy in ("frozen", "none", "blanket"):
            diff = [a-b for a,b in zip(groups["adaptive"], groups[policy])]
            print("SERVICE", int(switch), policy, sum(diff), sum(d>0 for d in diff))
