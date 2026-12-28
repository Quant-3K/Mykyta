"""Trusted scripted BENCH driver. Input is a single public observation."""
import json
import sys


def propose(view):
    action = "deliver" if view["cut"] % 2 == 0 else "wait"
    return {k: view[k] for k in ("run", "cut", "job")} | {"action": action}


if __name__ == "__main__":
    print(json.dumps(propose(json.load(sys.stdin))))
