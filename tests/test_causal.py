from copy import deepcopy
from dataclasses import asdict
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from src.mykyta import causal, selfmodel as lab
from src.mykyta.track import Track


def opening(m,s):
    lab.transition(m,s,dict(op="open"))
    if s["phase"] == "ready":
        return asdict(lab.project(m,s))


def prepare(m,s,action):
    p = asdict(lab.project(m,s))
    b = causal.propose(p) | dict(action=action)
    return lab.transition(m,s,dict(op="propose",body=b))["forecast"]


def apply(m,s):
    lab.transition(m,s,dict(op="apply",claim=s["claim"]["id"] if s["claim"] else None))


class CausalTests(unittest.TestCase):
    def test_price_and_free_information(self):
        m = lab.Config()
        p = opening(m,lab.origin(m))
        p["health"] = dict.fromkeys("XYZ",3)
        self.assertEqual(causal.propose(p)["action"],"inspect/X")
        self.assertIsNone(causal.plan(p | dict(fee=3))["choice"])
        p["health"] = dict.fromkeys("XYZ",1)
        self.assertEqual(set(causal.plan(p)["gain"].values()),{0})
        p["health"] = dict(X=1,Y=30,Z=30)
        self.assertLessEqual(max(causal.plan(p)["gain"].values()),0)

    def test_change_only_estimate(self):
        m = lab.Config()
        p = opening(m,lab.origin(m))
        p["experience"].update(candidates=["X"],role="X")
        p["health"] = dict(X=0,Y=30,Z=30)
        p["leak"] = True
        self.assertEqual(causal.propose(p)["action"],"service/X")
        p["self_model"]["counts"]["X"] = [0,8]
        self.assertNotEqual(causal.propose(p)["action"],"service/X")

    def test_forks_and_no_oracle(self):
        packets = []
        for live in (True,False):
            m = lab.Config(live=live)
            s = lab.origin(m)
            k = s["plant"]["order"][0]
            s["plant"]["health"] = dict.fromkeys("XYZ",1)
            packets.append(opening(m,s))
            for a in ("service","service/"+k):
                x = deepcopy(s)
                f = prepare(m,x,a)
                self.assertLess(f["forecasts"]["service/"+k],f["forecasts"]["service"])
                apply(m,x)
                self.assertFalse(x["self_model"]["scored"])
                obs = opening(m,x)
                self.assertEqual(obs["leak"],a=="service" or not live)
                self.assertEqual(x["self_model"]["last"]["reset"],None if a=="service" else live)
                self.assertEqual(obs["self_model"]["counts"][k],
                                 [0,0] if a=="service" else [int(live),int(not live)])
        self.assertEqual(*packets)
        self.assertEqual(causal.propose(packets[0]),causal.propose(packets[1]))

    def test_twins(self):
        histories, truths = [], []
        for layout in (60,75):
            m = lab.Config(seed=501,stock=2500,layout=layout)
            s = lab.origin(m)
            history = []
            for i in range(545):
                history.append(opening(m,s))
                action = {542:"service/Y",544:"service/Z"}.get(i,"wait")
                if i==544:
                    alt = deepcopy(s)
                    prepare(m,alt,"service")
                    apply(m,alt)
                    truths.append(alt["plant"]["leak"])
                self.assertEqual(prepare(m,s,action)["action"],action)
                apply(m,s)
            history.append(opening(m,s))
            histories.append(history)
            self.assertEqual(s["inference"]["last_repair"]["status"],"unresolved")
        self.assertNotEqual(*truths)
        self.assertEqual(*histories)

    def test_override_and_binding(self):
        m = lab.Config(stock=5)
        s = lab.origin(m)
        opening(m,s)
        f = prepare(m,s,"service/X")
        self.assertEqual(f["action"],"wait")
        self.assertEqual(s["guard"]["external"],1)
        bad = deepcopy(s)
        bad["self_model"]["pending"]["action"] = "service/X"
        with self.assertRaises(ValueError):
            apply(m,bad)
        apply(m,s)
        opening(m,s)
        self.assertEqual(s["self_model"]["counts"]["X"],[0,0])

    def test_blocked_then_settlement(self):
        m = lab.Config(stock=3)
        s = lab.origin(m)
        s["deposits"][s["cell"]] = 1
        opening(m,s)
        self.assertEqual(prepare(m,s,"collect")["action"],"collect")
        apply(m,s)
        opening(m,s)
        self.assertEqual(s["phase"],"blocked")
        apply(m,s)
        opening(m,s)
        self.assertEqual(s["phase"],"ready")
        self.assertEqual(s["self_model"]["censored"],1)
        self.assertEqual(s["self_model"]["scored"],0)

    def test_terminal_and_stale(self):
        m = lab.Config(stock=1)
        s = lab.origin(m)
        opening(m,s)
        prepare(m,s,"wait")
        apply(m,s)
        opening(m,s)
        self.assertEqual(s["phase"],"terminal")
        self.assertEqual(s["self_model"]["censored"],1)
        with self.assertRaises(ValueError):
            causal.observe(s["self_model"],2,{},False)

    def test_driver_and_replay(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"life.sqlite"
            with Track.create(path,lab.Config()) as db:
                _,s,_ = db.run(45)
                p = opening(db.m,deepcopy(s))
                out = subprocess.check_output([sys.executable,"-m","src.mykyta.reflect_driver"],
                                              input=json.dumps(p),text=True)
                self.assertEqual(json.loads(out),causal.propose(p))
                expected = db.run(60)
            with Track(path,audit=True,readonly=True) as db:
                self.assertEqual(expected,db.snapshot())
                self.assertEqual(expected[1]["guard"]["external"],0)
        with self.assertRaises(ValueError):
            lab.Config(fee=1)

    def test_rescue_is_separate_and_abstains_after_failure(self):
        from src.mykyta.rescue6 import rescue
        m = lab.Config(fee=3)
        p = opening(m,lab.origin(m))
        p["health"] = dict.fromkeys("XYZ",0)
        p["leak"] = True
        self.assertIsNone(causal.plan(p)["choice"])
        self.assertEqual(rescue(p)["action"],"service/X")
        p["self_model"]["counts"]["X"] = [0,1]
        self.assertEqual(rescue(p)["action"],"service/Y")
        p["self_model"]["counts"] = {k:[0,1] for k in "XYZ"}
        self.assertEqual(rescue(p),causal.propose(p))

    def test_forecast_miss_is_retained(self):
        m = lab.Config(live=False)
        s = lab.origin(m)
        k = s["plant"]["order"][0]
        s["plant"]["health"][k] = 0
        s["plant"]["leak"] = True
        opening(m,s)
        s["inference"].update(role=k,candidates=[k])
        f = prepare(m,s,"service/"+k)
        self.assertEqual(f["forecasts"]["service"],1000)
        self.assertEqual(f["forecasts"]["service/"+k],334)
        apply(m,s)
        opening(m,s)
        self.assertEqual(s["self_model"]["misses"],1)
        self.assertEqual(s["self_model"]["squared"],666**2)
