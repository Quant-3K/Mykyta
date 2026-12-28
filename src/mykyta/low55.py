"""Exploratory equal-stock tariff controls. See STAGE-5.5-FOLLOWUP.md."""
from .study55 import run
from .uncertainty import Config
import argparse
import json


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--seed",type=int,choices=range(557,563))
    seed=p.parse_args().seed
    for i in ([seed] if seed else range(557,563)):
        for rule,fee in (("passive",0),("active",0),("active",3)):
            result=run(Config(seed=i,stock=20,rule=rule,fee=fee),3000)
            print(json.dumps(result,sort_keys=True),flush=True)
