from copy import deepcopy
from dataclasses import asdict
from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from src.mykyta import mind
from src.mykyta.observatory import cycle
from src.mykyta.reflect import Config, Reflect, origin, project, transition
from src.mykyta.world import World
from src.mykyta.explorer import propose as original


class ReflectionTests(unittest.TestCase):
    def test_alternative_and_sham(self):
        m = Config()
        s = origin(m)
        s.update(phase="ready", cut=2)
        s["trials"]["12"] = {"hits": 1, "misses": 0, "at": 1}
        packet = asdict(project(m, s))
        k = "repeat/" + str(packet["observation"]["signal"])
        packet["memory"]["opportunity"] = 4
        packet["memory"]["tables"][k] = [4, 4]
        self.assertEqual(mind.propose(packet)["action"], "collect")
        sham = deepcopy(packet)
        sham["memory"]["tables"]["clear/wait"] = [1, 2]
        self.assertEqual(mind.propose(sham), mind.propose(packet))
        other = deepcopy(packet)
        other["memory"]["tables"][k] = [0, 4]
        self.assertNotEqual(mind.propose(other), mind.propose(packet))
        self.assertEqual(other["observation"], packet["observation"])
        self.assertNotEqual(mind.propose(packet | {"mode": "shadow"}), mind.propose(packet))

    def test_public_boundary(self):
        m = Config()
        a = origin(m)
        a.update(phase="ready", weather=2)
        b = dict(a, weather=0, optics=1)
        self.assertEqual(project(m, a), project(m, b))
        for k in ("optics", "drive", "weather", "deposits", "sources", "seed", "capacity", "stream"):
            self.assertNotIn('"' + k + '"', json.dumps(asdict(project(m, a))))
        with Reflect(":memory:") as w:
            w.open_cut(0)
            before = w.snapshot()
            body = mind.propose(asdict(project(m, before[1])))
            with self.assertRaises(ValueError):
                w.submit(1, body | {"prediction": {"grant": True}})
            self.assertEqual(before, w.snapshot())

    def test_timely_evidence_and_corruption(self):
        with Reflect(":memory:") as w:
            w.open_cut(0)
            p = w.step(mind.propose)["prediction"]
            self.assertEqual(p["cut"], 0)
            self.assertEqual(p["targets"]["move"][1], 0.5)
            w.step(mind.propose)
            self.assertEqual(w.snapshot()[1]["memory"]["evaluated"], 0)
            w.step(mind.propose)
            mem = w.snapshot()[1]["memory"]
            self.assertEqual(mem["evaluated"], 1)
            self.assertEqual(mem["loss"]["move"], [0.25, 0.25, 1])
            w.db.execute("UPDATE journal SET event='{}' WHERE seq=2")
            with self.assertRaises(ValueError):
                w.verify()

    def test_paid_low_probes(self):
        choices = {}
        for stream in range(32):
            m = Config(stream=stream)
            s = origin(m)
            s["drive"] = 1
            for _ in range(4):
                transition(m, s, {"op": "open"})
                body = mind.propose(asdict(project(m, s)))
                transition(m, s, {"op": "propose", "body": body})
                transition(m, s, {"op": "apply", "claim": s["claim"]["id"]})
            mem = s["memory"]
            self.assertEqual(mem["completed"], 1)
            for arm in ("service", "wait"):
                key = "clear/" + arm
                if key in mem["tables"]:
                    choices[arm] = mem["tables"][key]
            self.assertGreaterEqual(s["scans"], 2)
        self.assertEqual(choices, {"service": [1, 1], "wait": [0, 1]})

    def test_resume_during_probe(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "mind.sqlite"
            m = Config(stock=300)
            with Reflect(path, m) as w:
                for _ in range(100):
                    s = cycle(w, mind.propose)
                    if s["memory"]["assignment"]:
                        break
                self.assertTrue(s["memory"]["assignment"])
                cut = s["cut"]
            with Reflect(path) as w, Reflect(":memory:", m) as ref:
                for _ in range(cut + 3):
                    cycle(ref, mind.propose)
                for _ in range(3):
                    cycle(w, mind.propose)
                self.assertEqual(w.verify(), ref.verify())
                self.assertGreater(w.snapshot()[1]["memory"]["completed"], 0)

    def test_original_equivalence(self):
        with World(":memory:") as old, Reflect(":memory:", Config(mode="original")) as new:
            for _ in range(40):
                a = cycle(old, original)
                b = cycle(new, mind.propose)
                for k in ("stock", "drive", "optics", "cell", "collected", "trials"):
                    self.assertEqual(a[k], b[k])

    def test_stage3_cli(self):
        with tempfile.TemporaryDirectory() as d:
            cmd = [sys.executable, "-m", "src.mykyta.stage3", "--db", str(Path(d)/"r.sqlite")]
            a = json.loads(subprocess.check_output(cmd + ["--cuts", "4"], timeout=40))
            self.assertEqual(a["state"]["memory"]["evaluated"], 3)
            self.assertEqual(json.loads(subprocess.check_output(cmd + ["--cuts", "0"])), a)
