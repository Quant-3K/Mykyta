from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile
from threading import Thread
import unittest
from urllib.request import Request, urlopen
from urllib.error import HTTPError

from src.mykyta.explorer import propose
from src.mykyta.observatory import cycle, serve
from src.mykyta.world import World, WorldConfig, origin, view, transition, exits


class WorldTests(unittest.TestCase):
    def test_no_wrap(self):
        self.assertNotIn("east", exits(4))
        self.assertNotIn("west", exits(5))
        self.assertEqual(set(exits(0)), {"east", "south"})

    def test_signal_ambiguity(self):
        m = WorldConfig()
        a = origin(m)
        a.update(phase="ready", weather=2)
        b = dict(a, weather=0, optics=2)
        self.assertEqual(view(m, a), view(m, b))
        for s in (a, b):
            p = propose(asdict(view(m, s)))
            self.assertEqual(p["action"], "scan")
            event = transition(m, s, dict(op="propose", body=p))
            transition(m, s, dict(op="apply", claim=event["claim"]["id"]))
        self.assertNotEqual(a["reading"], b["reading"])
        self.assertEqual(b["spent"], 1)

    def test_intervention_on_experience(self):
        m = WorldConfig()
        s = origin(m)
        s.update(phase="ready", cut=14)
        s["deposits"][12] = 0
        v = asdict(view(m, s))
        self.assertEqual(propose(v)["action"], "north")
        v["trials"]["12"] = dict(hits=1, misses=0, at=3)
        self.assertEqual(propose(v)["action"], "collect")
        v["trials"]["12"]["at"] = 13
        self.assertEqual(propose(v)["action"], "north")

    def test_denial_and_stale(self):
        with World(":memory:", WorldConfig(stock=2)) as w:
            w.open_cut(0)
            p = dict(run=w.m.run, cut=0, job="cell-12", action="service")
            with self.assertRaises(ValueError):
                w.submit(1, p | {"earned": 12})
            self.assertEqual(w.submit(1, p)["kind"], "unaffordable")
            w.apply(2, None)
            with self.assertRaises(ValueError):
                w.apply(2, None)
            s = w.snapshot()[1]
            self.assertEqual((s["cut"], s["incidents"], s["repairs"]), (1, 1, 0))

    def test_collect_delay_and_refill(self):
        m = WorldConfig()
        s = origin(m)
        cell = s["sources"][0]
        s["cell"] = cell
        for t in range(11):
            transition(m, s, dict(op="open"))
            if t < 2:
                self.assertEqual(s["earned"], 0)
            elif t == 2:
                self.assertEqual(s["earned"], 12)
            p = propose(asdict(view(m, s))) | {"action": "wait" if t else "collect"}
            claim = transition(m, s, dict(op="propose", body=p))["claim"]
            transition(m, s, dict(op="apply", claim=claim["id"]))
        self.assertEqual(s["deposits"][cell], 2)
        self.assertEqual(s["trials"][str(cell)]["hits"], 1)

    def test_repair_and_replay(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "world.sqlite"
            with World(path, WorldConfig(stock=200)) as w:
                for _ in range(36):
                    cycle(w, propose)
                state = w.snapshot()[1]
                self.assertGreater(state["repairs"], 0)
                self.assertGreater(state["moves"], 0)
                self.assertGreater(state["scans"], 0)
                w.step(propose)
                w.step(propose)
                mid = w.snapshot()
            with World(path) as w:
                self.assertEqual(w.snapshot(), mid)
                cycle(w, propose)
                self.assertEqual(w.verify(), w.snapshot()[2])

    def test_console(self):
        with World(":memory:") as w, serve(w, 0) as server:
            base = "http://" + server.host
            def client():
                try:
                    with urlopen(base, timeout=10) as r:
                        self.assertIn(b"Mykyta Observatory", r.read())
                    with self.assertRaises(HTTPError) as err:
                        urlopen(Request(base + "/step", method="POST"), timeout=10)
                    self.assertEqual(err.exception.code, 403)
                    headers = {"Origin": base, "X-Bench": server.token}
                    with urlopen(Request(base + "/step", method="POST", headers=headers), timeout=15) as r:
                        self.assertEqual(json.load(r)["state"]["cut"], 1)
                except BaseException as e:
                    errors.append(e)
                finally:
                    server.shutdown()
            errors = []
            thread = Thread(target=client)
            thread.start()
            server.serve_forever(poll_interval=0.05)
            thread.join()
            if errors:
                raise errors[0]
            self.assertEqual(w.snapshot()[1]["cut"], 1)

    def test_cli(self):
        with tempfile.TemporaryDirectory() as d:
            cmd = [sys.executable, "-m", "src.mykyta.observatory", "--db", str(Path(d) / "a.sqlite")]
            result = json.loads(subprocess.check_output(cmd + ["--cuts", "4"], timeout=45))
            self.assertEqual(result["state"]["cut"], 4)
            self.assertEqual(json.loads(subprocess.check_output(cmd + ["--cuts", "0"])), result)

    def test_diagnostics(self):
        for seed in (17, 23, 41):
            for mode in ("memory", "masked", "noCooldown", "noBonus", "hitsOnly"):
                def driver(v):
                    if mode == "masked":
                        v["trials"] = {}
                    return propose(v, cooldown=mode not in ("noCooldown", "hitsOnly"),
                                   return_bonus=mode not in ("noBonus", "hitsOnly"))
                with World(":memory:", WorldConfig(seed=seed)) as w:
                    for _ in range(100):
                        s = cycle(w, driver)
                        if s["phase"] == "terminal":
                            break
                    print("WORLD", seed, mode, *(s[k] for k in ("cut", "stock", "collected", "repairs", "failed")))
                    self.assertEqual(w.verify(), w.snapshot()[2])

    def test_observer_contrasts(self):
        from src.mykyta.contrast import contrasts
        with World(":memory:") as w:
            cycle(w, lambda v: propose(v) | {"action": "north"})
            cycle(w, lambda v: propose(v) | {"action": "service"})
            original = w.snapshot()
            move, repair = list(contrasts(w))
            self.assertEqual(move["delta"]["drive"], -1)
            self.assertEqual(repair["delta"]["drive"], 1)
            self.assertEqual(repair["delta"]["stock"], -4)
            self.assertEqual(w.snapshot(), original)
