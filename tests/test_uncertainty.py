from copy import deepcopy
from dataclasses import asdict
from itertools import product
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.mykyta import uncertainty as lab, hypotheses as h, world
from src.mykyta.probes55 import twin, stress, opening, finish
from src.mykyta.track import Track
from src.mykyta.observatory import isolated
from src.mykyta.study55 import run


class Audit55(unittest.TestCase):
    def test_matched_histories_then_paid_test(self):
        a,b = twin(60),twin(75)
        self.assertEqual(a["history"],b["history"])
        self.assertEqual(a["packets"],546)
        self.assertNotEqual(a["ordinary_leak"],b["ordinary_leak"])
        for r in (a,b):
            self.assertEqual(r["choice"],"service/Z")
            self.assertEqual(r["claim"]["status"],"unresolved")
            self.assertEqual(r["claim"],r["retained"])
            self.assertEqual(r["before"],["Y","Z"])
            self.assertEqual(r["after"],r["truth"])
            self.assertEqual((r["probe"],r["price"]),("inspect/Y",1))

    def test_audit_stress_preserves_failure(self):
        outcomes=list(stress())
        self.assertEqual([r["cut"] for r in outcomes],[58,85,60,60])
        self.assertEqual([r["prior_replacements"] for r in outcomes],[0]*4)
        self.assertEqual([r["decision"]["cost"] for r in outcomes],[2,6,6,6])
        self.assertEqual([r["decision"]["released"] for r in outcomes],[0,2,0,0])

    def test_all_binary_observation_classes(self):
        for levels,role,port in product(product((0,1),repeat=3),"XYZ","XYZ"):
            health=dict(zip("XYZ",levels))
            leak=not health[role]
            muted=not (health | {port:0})[role]
            expected=[q for q in "XYZ" if (not health[q])==leak and
                      (not (health | {port:0})[q])==muted]
            mem=h.empty()
            h.update(mem,health,leak,dict(t=2,port=port,muted=muted),2)
            self.assertEqual(mem["candidates"],expected)
            self.assertEqual(mem["role"],role if len(expected)==1 else None)
        with self.assertRaisesRegex(ValueError,"Contradictory"):
            h.update(h.empty(),dict(X=0,Y=0,Z=0),False,None,42)

    def test_no_false_necessity_including_sham(self):
        for levels,role,port,live in product(product((0,1,2),repeat=3),"XYZ","XYZ",(True,False)):
            prior=dict(zip("XYZ",levels))
            healed=prior | {port:48} if live else prior
            after={k:max(0,v-1) for k,v in healed.items()}
            mem=h.empty()
            rec=dict(t=10,port=port,prior=prior[port])
            h.update(mem,after,after[role]==0,rec,10)
            verdict=mem["last_repair"]["status"]
            if after[role]==0:
                self.assertEqual(verdict,"no_recovery")
            elif verdict!="unresolved":
                self.assertEqual(verdict=="necessary",prior[role]<=1)

    def test_passive_and_stale_evidence(self):
        m=lab.Config(rule="passive")
        s=lab.origin(m)
        packet=opening(m,s)
        self.assertNotIn("order",packet)
        self.assertNotIn("switches",packet)
        self.assertNotIn("live",packet)
        self.assertEqual(isolated(packet),h.propose(packet))
        self.assertFalse(h.propose(packet)["action"].startswith("inspect/"))
        mem=h.empty()
        h.update(mem,dict(X=8,Y=9,Z=0),False,dict(t=0,port="Y",muted=True),2)
        self.assertEqual(mem["candidates"],["X","Y"])
        self.assertIsNone(mem["last_test"])

    def test_envelope_is_exact_for_no_repair_worst_case(self):
        for hs in product((0,1,2,5,9,48),repeat=3):
            health=dict(zip("XYZ",hs))
            for days in range(12):
                oracle=sum(max(2 if v<=j else 0 for v in hs) for j in range(1,days+1))
                self.assertEqual(lab.envelope(health,days),oracle)

    def test_return_prefixes_against_worst_drain(self):
        # Use the real world, a blocked actuator and complete wear. Independently
        # compute the fuel, travel and wait cost at the threshold.
        for cell,fuel in product(range(25),(0,1,12)):
            distance=cell//5+cell%5
            service=int(fuel<distance)
            cash=(11+2*distance+5*service)+2*9
            m=lab.Config(live=False,stock=cash+1)
            s=lab.origin(m)
            s.update(cell=cell,drive=fuel,sources=[0],deposits=[0]*25)
            s["plant"]["health"]=dict.fromkeys("XYZ",0)
            s["guard"].update(home=0,harvest=0,drive=fuel)
            for _ in range(11):
                p=opening(m,s)
                self.assertIsNotNone(p)
                e=finish(m,s,p,"invalid")
                self.assertEqual(e["scope"]["scope"],"return")
                self.assertLessEqual(e["loss"],e["cost"])
                if s["pending"]:
                    break
            self.assertTrue(s["pending"])
            self.assertEqual(s["cell"],0)
            finish(m,s,opening(m,s),"invalid")
            self.assertIsNotNone(opening(m,s))
            self.assertGreaterEqual(s["earned"],12)

    def test_price_binding_restart_and_no_live_write(self):
        with TemporaryDirectory() as d:
            path=Path(d)/"trial.sqlite"
            with Track.create(path,lab.Config(fee=3)) as db:
                db.step(db.driver)
                db.step(db.driver)
                _,s,_=db.snapshot()
                self.assertEqual(s["reserved"],4)
                bad=deepcopy(s)
                bad["risk"]["booking"]["extra"]=0
                with self.assertRaisesRegex(ValueError,"binding"):
                    lab.transition(db.m,bad,dict(op="apply",claim=s["claim"]["id"]))
            with Track(path,audit=True) as db:
                db.step(db.driver)
                s=db.snapshot()[1]
                self.assertEqual(s["plant"]["health"],dict.fromkeys("XYZ",47))
                self.assertEqual((s["spent"],s["risk"]["cost"]),(5,4))
                self.assertIsNone(s["inference"]["last_test"])
                db.step(db.driver)
                self.assertEqual(db.snapshot()[1]["inference"]["last_test"]["cut"],0)
                db.verify()

    def test_unaffordable_diagnostic_and_early_terminal(self):
        m=lab.Config(fee=3,stock=3,seed=202)
        s=lab.origin(m)
        e=finish(m,s,opening(m,s),"inspect/Y")
        self.assertEqual(e["action"],"collect")
        self.assertEqual(s["risk"]["tests"],0)
        self.assertEqual(s["meter"]["diagnostics"],0)
        row=run(lab.Config(seed=201,stock=1),50)
        self.assertLess(row["cut"],50)
        self.assertEqual(row["eligible"],25)

    def test_tariff_and_revision_guard(self):
        for args in (dict(fee=True),dict(fee=2),dict(revision="wrong"),dict(rule="oracle")):
            with self.assertRaises(ValueError):
                lab.Config(**args)
