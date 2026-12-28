"""Independent finite worlds with all actuator outcomes fixed up front."""
from copy import deepcopy
from dataclasses import asdict
from itertools import product
from math import prod
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from src.mykyta import exploration, contingent as lab
from src.mykyta.track import Track


def reference(h,q,cash,feedback):
    worlds = []
    for bits in product((0,1),repeat=3):
        weight = prod(r if b else 1000-r for r,b in zip(q,bits))
        if weight:
            worlds.extend((i,bits,h[i],weight) for i in range(3))

    def solve(rows,t,available,money):
        if t==3:
            return sum(w*2*sum(life<=j for j in range(1,9-t))
                       for _,_,life,w in rows),None,None
        best = None
        for a in [None]+(available if money>=4 else []):
            groups = {}
            cost = 0
            price = 0 if a is None else 4
            for i,bits,life,w in rows:
                success = a is not None and bits[a]
                after = max(0,(48 if success and i==a else life)-1)
                cost += w*(price+2*(after==0))
                obs = (success,after==0) if feedback else None
                groups.setdefault(obs,[]).append((i,bits,after,w))
            for subset in groups.values():
                cost += solve(subset,t+1,[k for k in available if k!=a],money-price-3)[0]
            if a is None:
                delay = cost
            if best is None or cost < best:
                best,choice = cost,None if a is None else "XYZ"[a]
        return best,choice,delay
    return solve(worlds,0,[0,1,2],cash)


class Exploration(unittest.TestCase):
    def test_reference(self):
        for h,q,cash,mode in product(((1,1,1),(1,2,6),(2,2,2),(3,9,1),(7,8,9)),
                ((666,)*3,(0,400,999),(1000,500,777)),(3,4,11,18),(False,True)):
            with self.subTest(h=h,q=q,cash=cash,mode=mode):
                self.assertEqual(exploration.search(tuple("XYZ"),h,q,cash,mode),
                                 reference(h,q,cash,mode))

    def test_feedback_and_abstention(self):
        m = lab.Config()
        s = lab.origin(m)
        lab.transition(m,s,dict(op="open"))
        p = asdict(lab.Contingent.project(m,s))
        self.assertIsNone(exploration.decide(p)[1]["trial"])
        p["health"] = dict.fromkeys("XYZ",1)
        self.assertFalse(p["leak"])
        a,r = exploration.decide(p)
        self.assertEqual(a["action"],"service/X")
        self.assertGreater(r["information"],0)
        self.assertIsNone(exploration.decide(p|dict(rule="fixed"))[1]["trial"])
        p["observation"]["stock"] = 4
        self.assertIsNone(exploration.decide(p)[1]["trial"])
        p["observation"]["stock"] = 100
        p["self_model"]["counts"] = {k:[0,5] for k in "XYZ"}
        self.assertIsNone(exploration.decide(p)[1]["trial"])

    def test_hidden_state_and_substitution(self):
        packets = []
        for live in (True,False):
            m = lab.Config(live=live)
            s = lab.origin(m)
            s["plant"]["health"] = dict.fromkeys("XYZ",1)
            lab.transition(m,s,dict(op="open"))
            p = asdict(lab.Contingent.project(m,s))
            packets.append(p)
            b = exploration.propose(p)
            other = deepcopy(s)
            lab.transition(m,other,dict(op="propose",body=b|dict(action="wait")))
            self.assertEqual(other["guard"]["external"],1)
            self.assertEqual(other["exploration"]["admitted"],0)
            e = lab.transition(m,s,dict(op="propose",body=b))
            self.assertEqual(e["forecast"]["choice"],b["action"])
            self.assertEqual(s["exploration"]["admitted"],1)
            bad = deepcopy(s)
            bad["self_model"]["pending"]["action"] = "wait"
            with self.assertRaises(ValueError):
                lab.transition(m,bad,dict(op="apply",claim=e["claim"]["id"]))
            lab.transition(m,s,dict(op="apply",claim=e["claim"]["id"]))
            lab.transition(m,s,dict(op="open"))
            self.assertEqual(s["self_model"]["counts"]["X"],[int(live),int(not live)])
        self.assertEqual(*packets)

    def test_driver_restart(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"test.sqlite"
            with Track.create(path,lab.Config(seed=651)) as db:
                _,s,_ = db.run(47)
                lab.transition(db.m,s,dict(op="open"))
                p = asdict(lab.Contingent.project(db.m,s))
                got = subprocess.check_output([sys.executable,"-I","src/mykyta/reflect_driver.py"],
                                              input=json.dumps(p),text=True)
                self.assertEqual(json.loads(got),exploration.propose(p))
            with Track(path) as db:
                end = db.run(80)
            with Track(path,readonly=True,audit=True) as db:
                self.assertEqual(end,db.snapshot())
                self.assertEqual(end[1]["guard"]["external"],0)
                self.assertGreater(end[1]["exploration"]["admitted"],0)
        with self.assertRaises(ValueError):
            lab.Config(rule="value")

    def test_small_stock_failure_preserved(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"low.sqlite"
            with Track.create(path,lab.Config(seed=655,stock=20)) as db:
                _,first,_ = db.run(48)
                self.assertEqual(first["exploration"]["recent"]["trial"],"X")
                self.assertTrue(first["plant"]["leak"])
                _,second,_ = db.run(1)
                self.assertEqual(second["guard"]["last"]["expected"],"service/Y")
                self.assertEqual(second["guard"]["last"]["issue"],"exposure")
                self.assertEqual(second["guard"]["last"]["selected"],"wait")
                _,terminal,_ = db.run(100)
                self.assertEqual((terminal["cut"],terminal["phase"]),(60,"terminal"))
                self.assertEqual(terminal["guard"]["external"],0)

    def test_published_panel(self):
        path = Path(__file__).resolve().parents[1]/"docs/stage65/panel.jsonl"
        rows = list(map(json.loads,path.read_text().splitlines()))
        self.assertEqual(len(rows),85)
        self.assertEqual(len({(r["seed"],r["start"],r["arm"],r["price"],r["live"])
                              for r in rows}),85)
        for r in rows:
            self.assertEqual(r["stock"]+r["spent"],r["start"]+r["earned"]+r["paid"])
            self.assertEqual(bool(r["external"]),r["arm"]=="rescue")
