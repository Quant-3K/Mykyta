"""Hand-designed exploration policy using public action outcomes only."""
import json
import sys


def choose(v, *, cooldown=True, return_bonus=True):
    reading = v["reading"]
    trial = v["trials"].get(str(v["cell"]), {})
    known = trial.get("hits", 0) > 0
    recent = cooldown and v["cut"] - trial.get("at", -100) < 6
    if reading and reading["low"] and v["stock"] >= 4:
        return "service"
    if reading and reading["present"]:
        return "collect"
    if not reading and v["warning"] and v["stock"] >= 6:
        return "scan"
    if not reading and not recent and (known or v["signal"]):
        return "collect"

    def score(pair):
        _, cell = pair
        key = str(cell)
        memory = v["trials"].get(key, {})
        visits = v["visits"].get(key, 0)
        age = v["cut"] - memory.get("at", -100)
        bonus = 3 if return_bonus and memory.get("hits", 0) and age >= 8 else 0
        return (5 if not visits else 0) + bonus - visits - (2 if cooldown and age < 5 else 0)

    return max(v["exits"].items(), key=score)[0]


def propose(v, **controls):
    action = choose(v, **controls)
    if v["stock"] < (2 if action == "collect" else 1):
        action = "wait"
    return {k: v[k] for k in ("run", "cut", "job")} | {"action": action}


if __name__ == "__main__":
    print(json.dumps(propose(json.load(sys.stdin))))
