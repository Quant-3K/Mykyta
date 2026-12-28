from copy import deepcopy
from dataclasses import asdict
import unittest
from src.mykyta import audit66, causal, contingent, exploration, report66


class IntegratedAudit(unittest.TestCase):
    def test_identical_public_histories_before_first_trial(self):
        # Structural probe only. Matched latent roles are outside the released lives.
        m = contingent.Config(seed=655,stock=20)
        model = contingent.Contingent
        histories, outcomes = [], []
        for role in "XYZ":
            s = model.origin(m)
            s["plant"]["order"] = [role]+[k for k in "XYZ" if k!=role]
            history = []
            for t in range(48):
                model.transition(m,s,dict(op="open"))
                p = asdict(model.project(m,s))
                history.append(p)
                b = exploration.propose(p)
                model.transition(m,s,dict(op="propose",body=b))
                model.transition(m,s,dict(op="apply",claim=s["claim"]["id"]))
            self.assertEqual(b["action"],"service/X")
            outcomes.append(s["plant"]["leak"])
            histories.append(history)
        self.assertEqual(histories[0],histories[1])
        self.assertEqual(histories[0],histories[2])
        self.assertEqual(outcomes,[False,True,True])

    def test_success_can_raise_repair_demand(self):
        m = contingent.Config()
        s = contingent.origin(m)
        contingent.transition(m,s,dict(op="open"))
        p = asdict(contingent.Contingent.project(m,s))
        p["health"] = dict(X=2,Y=30,Z=30)
        p["self_model"]["counts"]["X"] = [4,0]
        self.assertIsNone(causal.plan(p)["choice"])
        p["self_model"]["counts"]["X"] = [5,0]
        b = exploration.propose(p)
        self.assertEqual(b["action"],"service/X")
        self.assertTrue(audit66.warning(p,b))
        self.assertNotEqual(audit66.intervention(p,"defer"),b)
        p["experience"].update(candidates=["X"],role="X")
        self.assertFalse(audit66.warning(p,b))
        self.assertEqual(audit66.intervention(p,"defer"),b)

    def test_diagnostic_memory_scope(self):
        m = contingent.Config()
        s = contingent.origin(m)
        contingent.transition(m,s,dict(op="open"))
        twin = deepcopy(s)
        twin["self_model"].update(misses=70,squared=70000000,scored=100)
        twin["exploration"].update(proposed=80,admitted=7)
        self.assertEqual(contingent.Contingent.project(m,s),contingent.Contingent.project(m,twin))

    def test_replay_and_release(self):
        rows = report66.read(report66.DOCS/"stage66/panel.jsonl")
        summary = report66.report(rows)
        self.assertEqual(len(summary),3)
        self.assertEqual(summary["651-656/20"]["warning_vs_paired_benefit"],
                         {"TN":1,"TP":3,"FP":2})
        self.assertEqual(summary,report66.json.loads(
            (report66.DOCS/"stage66/summary.json").read_text(encoding="utf8")))
        with self.assertRaises(ValueError):
            report66.report(rows[:-1])
        damaged = deepcopy(rows)
        next(r for r in damaged if r["arm"]=="original" and r["seed"]==651)["digest"] = "bad"
        with self.assertRaisesRegex(ValueError,"mismatch"):
            report66.report(damaged)
        original = audit66.run(655,20,"original",n=100,trace=True)
        published = next(r for r in rows if r["arm"]=="original" and r["seed"]==655 and r["start"]==20)
        self.assertEqual(original,published)
