"""Validate panel completeness and report the predeclared estimates."""
import json
from pathlib import Path
from statistics import mean
import sys


def summarize(path):
    rows = [json.loads(line) for line in Path(path).read_text().splitlines()]
    arms = [("adaptive", True, True), ("adaptive", False, True),
            ("frozen", True, True), ("frozen", False, True),
            ("direct", True, True), ("blanket", True, True), ("adaptive", True, False)]
    by = {}
    for r in rows:
        arm = (r["rule"], r["live"], r["rewire"])
        k = (r["seed"], arm)
        if k in by or arm not in arms or r["seed"] not in range(501, 507):
            raise ValueError("Duplicate or unexpected history")
        if (r["horizon"] != 3000 or r["opportunities"] != 1500 or r["divergent"]
                or r["stock"] + r["spent"] != 100 + r["earned"] + r["paid"]
                or r["survived"] != (r["cut"] == 3000)
                or not 0 <= r["post"] <= r["eligible"] <= 1500):
            raise ValueError("Invalid result")
        w = r["changes"]
        if len(w) != (2 if arm[2] else 0):
            raise ValueError("Wrong disturbances")
        if w and r["eligible"] != 1500 - (w[0]["start"]+1)//2:
            raise ValueError("Wrong denominator")
        success = bool(w) and r["survived"] and all(
            x["identified"] is not None and x["preventive"] is not None
            and x["start"] < x["identified"] <= x["start"]+100
            and x["identified"] <= x["preventive"] < x["end"] for x in w)
        if success != r["acquired"]:
            raise ValueError("Wrong acquisition classification")
        by[k] = r
    if len(by) != 42:
        raise ValueError("Incomplete panel")
    survival, service = [], []
    for a in arms:
        rs = [by[i, a] for i in range(501, 507)]
        survival.append(mean(r["survived"] for r in rs))
        service.append(mean(r["post"]/r["eligible"] for r in rs))
        print(a, "survivors", sum(r["survived"] for r in rs), "service", round(service[-1], 6),
              "mean stock", round(mean(r["stock"] for r in rs), 2),
              "mean attempts", round(mean(r["attempts"] for r in rs), 2))
    count = sum(by[i, arms[0]]["acquired"] for i in range(501, 507))
    delta = (survival[0]-survival[2]) - (survival[1]-survival[3])
    gaps = [service[0] - service[i] for i in (2, 4, 5)]
    print("Acquisition", count, "/ 6", count >= 5)
    print("Survival interaction", delta)
    print("Post-change gaps", gaps, "overall service criterion", min(gaps) >= 0.05)


if __name__ == "__main__":
    summarize(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]/"docs/stage5-panel.jsonl")
