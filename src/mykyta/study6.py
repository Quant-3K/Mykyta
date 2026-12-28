"""Frozen matched whole-life comparison. No feedback from observer to policy."""
import argparse
import json
from .study55 import run
from . import uncertainty as old, selfmodel as new


def panel(seed):
    if seed == 201:
        yield run(new.Config(seed=seed),30000)
        return
    for stock in (100,20):
        p = dict(seed=seed, stock=stock)
        yield run(old.Config(**p,rule="passive"),3000)
        for fee in (0,3):
            for engine in (old,new):
                yield run(engine.Config(**p,fee=fee),3000)
    for engine,rule in ((old,"passive"),(new,"value")):
        yield run(engine.Config(seed=seed,live=False,rule=rule),3000) | dict(sham=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    seeds = [*range(601,607),201]
    parser.add_argument("--seed",type=int, choices=seeds)
    arg = parser.parse_args().seed
    for seed in ([arg] if arg else seeds):
        for row in panel(seed):
            print(json.dumps(row,sort_keys=True),flush=True)
