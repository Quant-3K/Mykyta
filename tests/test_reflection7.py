from copy import deepcopy
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from src.mykyta import strategy, reflection7 as lab
from src.mykyta.track import Track


def evidence(net,packets=(64,64,64,64),start=0):
    mem = strategy.empty()
    cash,count = 100,0
    strategy.observe(mem,start,cash,count)
    for i,(x,n) in enumerate(zip(net,packets),1):
        cash += x
        count += n
        strategy.observe(mem,start+128*i,cash,count)
    return mem["last"]


class ReflectionTests(unittest.TestCase):
    def test_substitute_only_evidence(self):
        m = lab.Config()
        s = lab.origin(m)
        lab.transition(m,s,dict(op="open"))
        p = asdict(lab.project(m,s))
        p["health"] = dict(X=2,Y=30,Z=30)
        p["self_model"]["counts"]["X"] = [5,0]
        p["observation"]["cut"] = 512
        a = evidence([40,20,20,40])
        b = evidence([20,40,40,20])
        self.assertEqual(strategy.propose(p|dict(review=a))["action"],"service/X")
        self.assertNotEqual(strategy.propose(p|dict(review=b))["action"],"service/X")
        self.assertEqual(strategy.propose(p|dict(rule="shadow",review=b))["action"],"service/X")
        self.assertEqual(strategy.arm(1280,"reflective",b),"A")
        self.assertEqual(strategy.arm(512,"reflective",b|dict(vote="A")),"B")

    def test_boundaries_and_veto(self):
        self.assertEqual(evidence([0,4,4,0])["vote"],"B")
        self.assertEqual(evidence([0,3,4,0])["vote"],"hold")
        self.assertEqual(evidence([0,4,4,0],[64,63,64,64])["vote"],"hold")
        self.assertEqual(evidence([8,0,0,0])["vote"],"A")
        self.assertEqual([strategy.arm(i,"reflective",None) for i in (0,127,128,256,384,511,512,768)],
                         list("AABBAAAA"))

    def test_revision_and_incomplete(self):
        mem = strategy.empty()
        for start,net in [(0,[0,20,20,0]),(768,[30,0,0,30])]:
            cash = 100
            strategy.observe(mem,start,cash,0)
            for i,delta in enumerate(net,1):
                cash += delta
                strategy.observe(mem,start+128*i,cash,64*i)
        self.assertEqual(mem["changes"],1)
        self.assertEqual(mem["last"]["vote"],"A")
        for t in (1536,1792,1920,2048):
            strategy.observe(mem,t,100,0)
        self.assertEqual(mem["last"]["reason"],"incomplete")

    def test_guard_and_external_intervention(self):
        m = lab.Config(stock=5)
        s = lab.origin(m)
        lab.transition(m,s,dict(op="open"))
        p = asdict(lab.project(m,s))
        b = strategy.propose(p)|dict(action="service/X")
        e = lab.transition(m,s,dict(op="propose",body=b))
        self.assertEqual(e["decision"]["selected"],"wait")
        self.assertTrue(s["strategy"]["contaminated"])
        self.assertEqual(s["guard"]["external"],1)
        bad = deepcopy(s)
        bad["self_model"]["pending"]["action"] = "service/X"
        with self.assertRaises(ValueError):
            lab.transition(m,bad,dict(op="apply",claim=e["claim"]["id"]))
        lab.transition(m,s,dict(op="apply",claim=e["claim"]["id"]))
        lab.transition(m,s,dict(op="open"))
        self.assertEqual(s["self_model"]["counts"]["X"],[0,0])
        for t in (128,256,384,512):
            strategy.observe(s["strategy"],t,100,0)
        self.assertEqual(s["strategy"]["last"]["vote"],"hold")

    def test_observer_isolation(self):
        packets = []
        for live in (True,False):
            m = lab.Config(live=live)
            s = lab.origin(m)
            lab.transition(m,s,dict(op="open"))
            packets.append(asdict(lab.project(m,s)))
        self.assertEqual(*packets)
        self.assertFalse({"order","actual","switches","live","seed"} & packets[0].keys())
        with self.assertRaises(ValueError):
            lab.Config(rule="active")

    def test_replay_witness_and_real_alternative(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"stage7.sqlite"
            with Track.create(path,lab.Config(seed=701)) as db:
                db.run(512)
            with Track(path) as db:
                db.step(db.driver)
                p = asdict(lab.project(db.m,db.snapshot()[1]))
                out = subprocess.check_output([sys.executable,"-I","src/mykyta/reflect_driver.py"],
                                              input=json.dumps(p),text=True)
                self.assertEqual(json.loads(out),strategy.propose(p))
                self.assertEqual(p["review"]["vote"],"B")
                for _ in range(256):
                    s = db.snapshot()[1]
                    if s["phase"]=="opening":
                        db.step(db.driver)
                        s = db.snapshot()[1]
                    before = deepcopy(s)
                    db.step(db.driver)
                    after = db.snapshot()[1]
                    if after["strategy"]["witness"]:
                        packet = asdict(lab.project(db.m,before))
                        alt = strategy.action(packet,"A")
                        ev = lab.transition(db.m,before,dict(op="propose",body=alt))
                        witness = after["strategy"]["witness"]
                        self.assertEqual(witness["A"],ev["decision"]["selected"])
                        self.assertNotEqual(witness["A"],witness["B"])
                        self.assertEqual(witness["B"],after["claim"]["body"]["action"])
                        break
                    db.step(db.driver)
                else:
                    self.fail("No operative use")
                end = db.run(100)
            with Track(path,audit=True,readonly=True) as db:
                self.assertEqual(end,db.snapshot())
                self.assertEqual(end[1]["guard"]["external"],0)

    def test_released_panel_and_negative_control(self):
        from src.mykyta import report7
        rows = list(map(json.loads,report7.PANEL.read_text(encoding="utf8").splitlines()))
        result = report7.summarize(rows)
        self.assertEqual(result,json.loads(report7.PANEL.with_name("summary.json").read_text(encoding="utf8")))
        with self.assertRaises(ValueError):
            report7.summarize(rows[:-1])
        item = next(r for r in rows if r["fork"] and "hit" in r["fork"])
        item["fork"]["hit"] = not item["fork"]["hit"]
        with self.assertRaises(ValueError):
            report7.summarize(rows)

    def test_replay_real_reviews_as_substitutions(self):
        from src.mykyta import report7
        rows = list(map(json.loads,report7.PANEL.read_text(encoding="utf8").splitlines()))
        records = [v for r in rows if r["arm"]=="reflective" and r["start"]==100
                   for v in r["reviews"] if v["cut"]==1280]
        a,b = [next(v for v in records if v["vote"]==key) for key in "AB"]
        m = lab.Config()
        s = lab.origin(m)
        lab.transition(m,s,dict(op="open"))
        p = asdict(lab.project(m,s))
        p["observation"]["cut"] = 1280
        p["health"] = dict(X=2,Y=30,Z=30)
        p["self_model"]["counts"]["X"] = [5,0]
        self.assertNotEqual(strategy.propose(p|dict(review=a)),strategy.propose(p|dict(review=b)))
        p["rule"] = "shadow"
        self.assertEqual(strategy.propose(p|dict(review=a)),strategy.propose(p|dict(review=b)))
