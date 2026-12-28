from copy import deepcopy
from dataclasses import asdict, replace
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.mykyta import maintenance as lab, upkeep
from src.mykyta.observatory import isolated, report
from src.mykyta.track import Track
from src.mykyta.stage5_study import score


def prepare(m, s, action):
    lab.transition(m, s, {"op": "open"})
    body = upkeep.propose(asdict(lab.project(m, s))) | dict(action=action)
    return lab.transition(m, s, dict(op="propose", body=body))


def apply(m, s):
    return lab.transition(m, s, dict(op="apply", claim=s["claim"]["id"]))


class MaintenanceTests(unittest.TestCase):
    def test_no_future_or_private_inputs(self):
        m = lab.Config()
        a = lab.origin(m)
        lab.transition(m, a, {"op": "open"})
        b = deepcopy(a)
        b["plant"]["order"].reverse()
        b["plant"]["switches"] = [1, 2]
        packet = asdict(lab.project(m, a))
        self.assertEqual(packet, asdict(lab.project(replace(m, live=False), b)))
        for k in ("order", "switches", "live", "seed", "rewire", "actual"):
            self.assertNotIn(k, packet)
        packet.update(health=dict(X=0, Y=0, Z=0), leak=True)
        self.assertEqual(isolated(packet), upkeep.propose(packet))
        self.assertEqual(isolated(packet)["action"], "service/X")

    def test_stale_and_negative_evidence(self):
        h = dict(X=47, Y=0, Z=0)
        memory = upkeep.empty()
        r = dict(target="X", before=True, at=7)
        upkeep.learn(memory, h, False, r, 9)
        self.assertIsNone(memory["role"])
        upkeep.learn(memory, h, False, r | dict(before=False), 8)
        self.assertIsNone(memory["role"])
        upkeep.learn(memory, h, False, r, 8)
        self.assertEqual(memory["role"], "X")
        upkeep.learn(memory, h, True, None, 9)
        self.assertIsNone(memory["role"])
        upkeep.learn(memory, h | dict(Y=47), False, dict(target="Y", at=9, before=True), 10)
        self.assertEqual((memory["first"], memory["role"], memory["changes"]), ("X", "Y", 1))

    def test_model_intervention_changes_action(self):
        m = lab.Config()
        s = lab.origin(m)
        lab.transition(m, s, {"op": "open"})
        p = asdict(lab.project(m, s))
        p.update(health=dict(X=3, Y=3, Z=3))
        p["experience"].update(role="X", first="X")
        self.assertEqual(upkeep.choose(p), "X")
        p["experience"]["role"] = "Y"
        self.assertEqual(upkeep.choose(p), "Y")
        self.assertEqual(upkeep.choose(p | {"rule": "frozen"}), "X")
        self.assertIsNone(upkeep.choose(p | {"rule": "direct"}))

    def test_compound_claim_and_sham(self):
        ids = set()
        for live, target in ((True, "X"), (True, "Y"), (False, "X")):
            m = lab.Config(live=live)
            s = lab.origin(m)
            s["plant"].update(order=list("XYZ"), health=dict(X=0, Y=0, Z=0), leak=True)
            event = prepare(m, s, "service/"+target)
            ids.add(event["claim"]["id"])
            self.assertEqual(event["claim"], s["claim"])
            self.assertEqual(s["reserved"], 4)
            corrupt = deepcopy(s)
            corrupt["claim"]["target"] = "Z"
            with self.assertRaisesRegex(ValueError, "binding"):
                apply(m, corrupt)
            result = apply(m, s)
            restored = live and target == "X"
            self.assertEqual(result["loss"], 0 if restored else 2)
            self.assertEqual(s["spent"], 5 if restored else 7)
            self.assertEqual(s["repairs"], 1)
            self.assertIsNone(s["plant"]["experience"]["role"])
            lab.transition(m, s, dict(op="open"))
            self.assertEqual(s["plant"]["experience"]["role"], "X" if restored else None)
        self.assertEqual(len(ids), 2)

    def test_substitution_prevents_auxiliary_effect(self):
        m = lab.Config(seed=202, stock=3)
        s = lab.origin(m)
        e = prepare(m, s, "service/Y")
        self.assertEqual(e["decision"]["selected"], "collect")
        self.assertNotIn("target", s["claim"])
        apply(m, s)
        self.assertEqual(s["plant"]["attempts"], 0)
        self.assertEqual(s["guard"]["coverage"], "conditional")

    def test_restore_during_bound_action_and_policy_check(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"admission.sqlite"
            with Track.create(path, lab.Config()) as t:
                t.step(t.driver)
                t.step(lambda p: upkeep.propose(p) | dict(action="service/Z"))
            with Track(path, audit=True) as t:
                t.step(t.driver)
                self.assertEqual(t.snapshot()[1]["plant"]["attempts"], 1)
                self.assertEqual(t.snapshot()[1]["guard"]["external"], 1)
                self.assertNotIn("switches", report(t)["state"]["plant"])
                t.verify()
            result = subprocess.run([sys.executable, "-m", "src.mykyta.platform", "audit",
                                     str(path), "--require-policy"], capture_output=True, text=True)
            self.assertIn("divergent proposals", result.stderr)

    def test_integrated_accounting_and_acquisition(self):
        with tempfile.TemporaryDirectory() as d:
            with Track.create(Path(d)/"trace.sqlite", lab.Config(seed=501)) as t:
                seq, s, chain = t.run(1900)
                self.assertEqual(t.verify(), chain)
                row = score(t, 1900)
                self.assertTrue(row["acquired"])
                self.assertEqual(row["divergent"], 0)
                self.assertEqual(sum(s["meter"].values()), 1000*s["spent"])
                self.assertEqual(s["meter"]["loss"], 1000*s["plant"]["loss"])
                self.assertEqual(s["plant"]["experience"]["changes"], 2)
                self.assertEqual(row["packets"], 950)
            with Track.create(Path(d)/"sham.sqlite", lab.Config(seed=501, live=False)) as t:
                t.run(3000)
                row = score(t, 3000)
                self.assertFalse(row["survived"])
                self.assertFalse(row["acquired"])
                self.assertEqual(row["eligible"], 1217)
                self.assertEqual(row["post"], 0)

    def test_bad_manifests(self):
        for kwargs in (dict(live=1), dict(rule="oracle"), dict(revision="other"), dict(schema=46)):
            with self.assertRaises(ValueError):
                lab.Config(**kwargs)

    def test_coincident_switch_can_mislead(self):
        # Deliberately retain this ambiguity: the leak can stop for another reason.
        m = lab.Config()
        s = lab.origin(m)
        s["plant"].update(order=list("XYZ"), switches=[0, 1000],
                          health=dict(X=0, Y=10, Z=0), leak=True)
        prepare(m, s, "service/Z")
        apply(m, s)
        lab.transition(m, s, dict(op="open"))
        self.assertEqual(lab.active(m, s["plant"], 0), "Y")
        self.assertEqual(s["plant"]["experience"]["role"], "Z")

    def test_leak_cannot_overdraw_or_create_debt(self):
        m = lab.Config(stock=2, seed=201)
        s = lab.origin(m)
        s["plant"]["health"] = dict(X=0, Y=0, Z=0)
        prepare(m, s, "wait")
        self.assertEqual(apply(m, s)["loss"], 1)
        self.assertEqual(s["stock"], 0)
        lab.transition(m, s, dict(op="open"))
        self.assertEqual(s["phase"], "terminal")
        self.assertEqual(s["spent"], 2)
