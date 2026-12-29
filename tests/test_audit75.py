from copy import deepcopy
import json
import unittest
from src.mykyta import report66, report7, report75, audit75, strategy


class ConformanceAudit(unittest.TestCase):
    def test_stage7_invalid_evidence(self):
        original = report66.read(report7.PANEL)
        for change in (
            lambda r:r.update(stock=r["stock"]-3000,spent=r["spent"]+3000),
            lambda r:r.update(use=9999),lambda r:r.update(witness=None),
            lambda r:r.update(reviews=r["reviews"][:1]),lambda r:r.update(changes=100),
            lambda r:r["fork"].update(prefix=""),lambda r:r.update(seed=811),
            lambda r:r["fork"]["A"].update(cut=766),
            lambda r:r["fork"]["A"].update(digest="x"),
            lambda r:r["reviews"][-1]["rows"][0].update(packets=70),
        ):
            rows = deepcopy(original)
            change(rows[1])
            with self.assertRaises(ValueError):
                report7.summarize(rows)

    def test_66_partitions(self):
        for key in ("off_role","early_ambiguous","blocked_repairs","loss"):
            rows = report66.read(report66.DOCS/"stage66/panel.jsonl")
            r = next(x for x in rows if x["arm"]=="defer")
            r[key] = -1 if key=="off_role" else 99999
            with self.assertRaises(ValueError):
                report66.report(rows)

    def test_control_at_choice_only(self):
        from dataclasses import asdict
        from src.mykyta import reflection7 as lab
        m = lab.Config()
        s = lab.origin(m)
        lab.transition(m,s,dict(op="open"))
        p = asdict(lab.project(m,s))
        p["health"] = dict(X=2,Y=30,Z=30)
        p["self_model"]["counts"]["X"] = [5,0]
        self.assertEqual(audit75.scheduled_b(p),strategy.action(p,"A"))
        p["observation"]["cut"] = 512
        self.assertEqual(audit75.scheduled_b(p),strategy.action(p,"B"))
        self.assertNotEqual(audit75.scheduled_b(p),strategy.propose(p))

    def test_published_and_counterexamples(self):
        rows = report66.read(report75.PANEL)
        self.assertEqual(report75.report(rows),json.loads(report75.PANEL.with_name(
            "summary.json").read_text(encoding="utf8")))
        for change in (lambda r:r.pop(),lambda r:r[0].update(use=0),
                       lambda r:r[0]["windows"][1].update(cut=512),
                       lambda r:r[0]["windows"][0].update(prefix="0"*64),
                       lambda r:r[0]["scheduled_B"].update(stock=-1)):
            bad = deepcopy(rows)
            change(bad)
            with self.assertRaises(ValueError):
                report75.report(bad)

    def test_integrity(self):
        import shutil
        import tempfile
        from pathlib import Path
        report75.integrity()
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)/"docs"
            shutil.copytree(report75.DOCS,root)
            item = root/"stage7/panel.jsonl"
            item.write_text(item.read_text(encoding="utf8")+" ",encoding="utf8")
            with self.assertRaisesRegex(ValueError,"Evidence changed"):
                report75.integrity(root)
