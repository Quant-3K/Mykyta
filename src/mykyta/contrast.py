"""Observer-only single-action counterfactuals on copies of logged paid states."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

from .world import World, transition


def branch(m, state, body):
    fork = deepcopy(state)
    decision = transition(m, fork, {"op": "propose", "body": body})
    if decision["kind"] != "reserved":
        raise ValueError("Inadmissible comparison")
    result = transition(m, fork, {"op": "apply", "claim": decision["claim"]["id"]})
    return result["kind"], fork


def contrasts(world):
    world.verify()
    rows = world.db.execute(
        "SELECT a.state,b.cmd,b.event,c.state FROM journal a "
        "JOIN journal b ON b.seq=a.seq+1 JOIN journal c ON c.seq=a.seq+2 "
        "ORDER BY a.seq")
    for before, command, event, actual in rows:
        if json.loads(event).get("kind") != "reserved":
            continue
        state = json.loads(before)
        body = json.loads(command)["body"]
        outcome, treated = branch(world.m, state, body)
        if treated != json.loads(actual):
            raise ValueError("Recorded effect differs from replay")
        _, control = branch(world.m, state, body | {"action": "wait"})
        yield dict(cut=state["cut"], action=body["action"], result=outcome,
                   delta={k: treated[k] - control[k] for k in
                          ("stock", "collected", "drive", "optics", "scans")},
                   pending_difference=len(treated["pending"]) - len(control["pending"]))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("db", type=Path)
    args = parser.parse_args()
    if not args.db.is_file():
        parser.error("Select an existing, closed world")
    with World(args.db) as w:
        for item in contrasts(w):
            print(json.dumps(item))
