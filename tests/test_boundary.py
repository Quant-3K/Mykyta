from copy import deepcopy
from dataclasses import asdict
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from src.mykyta.boundary import (Boundary, Config, compare, origin, project, route,
                                 transition, transmit)
from src.mykyta.individuate import learn, propose, verdict
from src.mykyta.observatory import cycle


def step(m, s, override=None):
    transition(m, s, {"op": "open"})
    packet = asdict(project(m, s))
    body = propose(packet)
    if override:
        body["action"] = override
    transition(m, s, {"op": "propose", "body": body})
    transition(m, s, {"op": "apply", "claim": s["claim"]["id"] if s["claim"] else None})
    return packet


class BoundaryTests(unittest.TestCase):
    def test_unidentifiable_twins(self):
        a, b = Config(stock=500), Config(stock=500, twin=1)
        left, right = origin(a), origin(b)
        for _ in range(115):
            packet = step(a, left)
            self.assertEqual(packet, step(b, right))
            for key in ("layout", "roles", "life", "twin", "switch", "seed"):
                self.assertNotIn('"' + key + '"', json.dumps(packet))
        net = left["network"]
        for port in net["roles"][3:]:
            self.assertGreaterEqual(net["beliefs"][port]["tested"], 2)
            self.assertIsNone(verdict(net["beliefs"][port]))
        self.assertNotEqual(transmit(a, net, 115, net["roles"][3]),
                            transmit(b, net, 115, net["roles"][3]))

    def test_permuted_roles_and_reclassification(self):
        for layout in (0, 2, 11):
            m = Config(layout=layout, stock=500)
            s = origin(m)
            for _ in range(60):
                step(m, s)
            net = s["network"]
            a, b, c = net["roles"][:3]
            rows = net["beliefs"]
            self.assertTrue(verdict(rows[a]))
            self.assertIs(verdict(rows[b]), False)
            self.assertTrue(verdict(rows[b], "command"))
            self.assertTrue(verdict(rows[c]))
            self.assertIs(verdict(rows[c], "command"), False)
            for _ in range(100):
                step(m, s)
            self.assertIs(verdict(rows[a]), False)
            self.assertIs(verdict(rows[b]), True)
            self.assertGreaterEqual(rows[a]["revisions"], 1)

    def test_counterfactuals_preserve_live_state(self):
        m = Config()
        s = origin(m)
        step(m, s)
        n = s["network"]
        a = route(m, n, 0)
        before = deepcopy(n)
        receipt = compare(m, n, 1, a)
        self.assertEqual(n, before)
        self.assertTrue(receipt["baseline"])
        self.assertFalse(receipt["muted"])
        learn(n["beliefs"], receipt)
        learn(n["beliefs"], receipt)
        r = n["beliefs"][a]
        learn(n["beliefs"], receipt | {"baseline": False})
        self.assertIs(verdict(r), True)
        learn(n["beliefs"], receipt | {"muted": True})
        self.assertIsNone(verdict(r))

    def test_use_and_sham(self):
        m = Config(stock=500)
        s = origin(m)
        for _ in range(41):
            step(m, s)
        transition(m, s, {"op": "open"})
        packet = asdict(project(m, s))
        packet["memory"]["assignment"] = None
        port = route(m, s["network"], s["cut"])
        packet["wear"][port] = True
        before = propose(packet)
        self.assertEqual(before["action"], "maintain/" + port)
        sham = deepcopy(packet)
        sham["beliefs"][port]["upkeep"] += 1
        self.assertEqual(propose(sham), before)
        sham["beliefs"][port]["needed"] = False
        self.assertNotEqual(propose(sham), before)
        self.assertEqual(sham["observation"], packet["observation"])

    def test_price_binding_and_accounting(self):
        with Boundary(":memory:") as w:
            w.open_cut(0)
            body = propose(asdict(project(w.m, w.snapshot()[1])))
            with self.assertRaises(ValueError):
                w.submit(1, body | {"price": 0})
            event = w.submit(1, body)
            self.assertEqual(w.snapshot()[1]["reserved"], 8)
            with self.assertRaises(ValueError):
                w.apply(2, "wrong")
            w.apply(2, event["claim"]["id"])
            self.assertEqual(w.snapshot()[1]["stock"], 91)
            self.assertEqual(w.snapshot()[1]["network"]["pending"], 2)
            with self.assertRaises(ValueError):
                w.apply(2, event["claim"]["id"])
            w.open_cut(3)
            self.assertEqual(w.snapshot()[1]["stock"], 92)
            body.update(cut=1)
            self.assertEqual(w.submit(4, body)["kind"], "invalid")
        with Boundary(":memory:", Config(stock=3)) as w:
            w.open_cut(0)
            body.update(cut=0)
            self.assertEqual(w.submit(1, body)["kind"], "unaffordable")

    def test_absent_and_restart(self):
        with Boundary(":memory:", Config(policy="absent")) as w:
            for _ in range(6):
                s = cycle(w, propose)
            self.assertFalse(s["network"]["built"])
            self.assertEqual(s["network"]["packets"], 0)
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "four.sqlite"
            with Boundary(path) as w:
                cycle(w, propose)
                cycle(w, propose)
                self.assertIsNotNone(w.snapshot()[1]["network"]["receipt"])
            with Boundary(path) as w, Boundary(":memory:") as ref:
                for _ in range(8):
                    cycle(w, propose)
                for _ in range(10):
                    cycle(ref, propose)
                self.assertEqual(w.verify(), ref.verify())

    def test_console_driver(self):
        with tempfile.TemporaryDirectory() as d:
            cmd = [sys.executable, "-m", "src.mykyta.stage4", "--db", str(Path(d)/"w.sqlite")]
            a = json.loads(subprocess.check_output(cmd + ["--cuts", "4"], timeout=40))
            self.assertTrue(a["state"]["network"]["built"])
            self.assertEqual(a["state"]["network"]["probes"], 1)
            self.assertEqual(json.loads(subprocess.check_output(cmd + ["--cuts", "0"])), a)
