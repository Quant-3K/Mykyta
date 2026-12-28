from dataclasses import asdict
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.mykyta import conformance as c, boundary, world
from src.mykyta.track import Track


def cycle(m, s, a):
    c.transition(m, s, dict(op="open"))
    if s["phase"] == "terminal":
        return
    decision = None
    if s["phase"] == "ready":
        v = world.view(m, s)
        p = dict(run=v.run, cut=v.cut, job=v.job, action=a)
        decision = c.transition(m, s, dict(op="propose", body=p))["decision"]
    c.transition(m, s, dict(op="apply", claim=s["claim"]["id"] if s["claim"] else None))
    return decision


class Repair(unittest.TestCase):
    def test_critical_every_proposal_and_bridge(self):
        for stock in (3, 4, 5):
            m = c.Config(seed=202, stock=stock)
            for a in [*world.COST, *boundary.PRICES, "unknown"]:
                s = c.origin(m)
                d = cycle(m, s, a)
                self.assertEqual((d["coverage"], d["selected"]), ("renewal", "collect"))
                self.assertEqual(s["incidents"], int(a != "collect"))
                for _ in range(30):
                    cycle(m, s, "invalid")
                    self.assertNotEqual(s["phase"], "terminal")
                self.assertGreaterEqual(s["earned"], 36)
                self.assertEqual(sum(s["guard"]["families"].values()), s["incidents"])

    def test_no_source_or_hidden_peeking(self):
        m = c.Config(stock=3, seed=201)
        s = c.origin(m)
        self.assertEqual(cycle(m, s, "north")["coverage"], "uncovered")
        self.assertIsNone(s["guard"]["home"])
        for _ in range(4):
            if s["phase"] == "terminal":
                break
            cycle(m, s, "wait")
        self.assertEqual(s["phase"], "terminal")
        m = c.Config(stock=4, seed=201)
        s = c.origin(m)
        self.assertEqual(cycle(m, s, "north")["coverage"], "three-openings")
        self.assertEqual(s["last"], "waited")
        for _ in range(3):
            cycle(m, s, "wait")
        self.assertNotEqual(s["phase"], "terminal")
        # A warning can invert the binary signal. Never trust it by itself.
        g = c.origin(m)["guard"]
        v = dict(cell=12, cut=8, warning=True, signal=1, reading=None, stock=2, exits={})
        self.assertEqual(c.decide(v, g, False, "wait")["coverage"], "uncovered")

    def test_all_return_paths_at_threshold(self):
        # Independent shortest-path cost by BFS. No bonus for network or receipts.
        for home in range(25):
            queue = [home]
            cost = {home: 11}
            for x in queue:
                for y in world.exits(x).values():
                    if y not in cost:
                        cost[y] = cost[x] + 2
                        queue.append(y)
            for x in queue[1:]:
                for fuel in range(13):
                    low = cost[x] + (5 if 2*fuel < cost[x]-11 else 0)
                    g = dict(home=home, drive=fuel, harvest=0, bridge=-1, coverage="unassessed")
                    v = dict(cell=x, cut=10, exits=world.exits(x), stock=low,
                             warning=True, signal=0, reading=None)
                    d = c.decide(v, g, False, "invalid")
                    self.assertEqual(d["minimum"], low)
                    self.assertEqual(d["coverage"], "renewal")
                    if d["selected"] == "service":
                        self.assertEqual(low-5, cost[x])
                    else:
                        self.assertGreater(fuel, 0)
                        self.assertEqual(cost[v["exits"][d["selected"]]], low-2)
                    v["stock"] -= 1
                    self.assertEqual(c.decide(v, g, False, "wait")["coverage"], "uncovered")

    def test_refill_all_offsets_and_adversarial_driver(self):
        seen = set()
        for seed in range(1, 250):
            m = c.Config(seed=seed, stock=3, capacity=1)
            s = c.origin(m)
            if not s["deposits"][12] or seed % 9 in seen:
                continue
            seen.add(seed % 9)
            for n in range(200):
                cycle(m, s, ("west", "service", "assemble", "scan", "unknown")[n % 5])
                self.assertEqual(s["guard"]["coverage"], "renewal")
                self.assertNotEqual(s["phase"], "terminal")
                self.assertEqual(s["guard"]["drive"], s["drive"])
        self.assertEqual(len(seen), 9)

    def test_revision_and_intervention(self):
        with self.assertRaises(ValueError):
            c.Config(revision="different")
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/"db"
            with Track.create(path, c.Config()) as t:
                t.driver = lambda p: c.individuate.propose(p) | {"action": "wait"}
                s = t.run(1)[1]
                self.assertEqual(s["guard"]["external"], 1)
                self.assertEqual(s["guard"]["last"]["expected"], "assemble")
                t.verify()
            result = subprocess.run([sys.executable, "-m", "src.mykyta.platform", "audit",
                                     str(path), "--require-policy"], capture_output=True, text=True)
            self.assertIn("divergent proposals", result.stderr)
            self.assertNotEqual(result.returncode, 0)

    def test_slot_and_tariff_limit(self):
        m = c.Config()
        s = c.origin(m)
        cycle(m, s, "scan")
        self.assertEqual(s["meter"]["effects"], 1000)
        self.assertEqual(s["meter"]["update"], 0)
        cycle(m, s, "wait")
        self.assertEqual(s["meter"]["update"], 150)
        self.assertEqual(sum(s["meter"].values()), 3000)
        s["memory"]["tables"] = {str(j): [0, 1] for j in range(201)}
        with self.assertRaisesRegex(ValueError, "capacity"):
            c.transition(m, s, dict(op="open"))

    def test_every_admitted_alternative_has_reserve(self):
        # Independent post-action bound. Exercise all distances, depleted and
        # working motors, all refill delays and both network catalogues.
        base = c.origin(c.Config())["guard"]
        prices = dict(north=1, south=1, east=1, west=1, wait=0, scan=1,
                      service=4, collect=2, assemble=8)
        for port in "ABCDE":
            prices["probe/" + port] = 1
            prices["maintain/" + port] = 4
        for cell in (0, 1, 2, 3, 4, 9, 14, 19, 24):
            distance = cell // 5 + cell % 5
            for fuel in (0, 2, 12):
                for age in range(10):
                    floor = (11+2*distance+5*(fuel < distance) if cell else 11-age)
                    for cash in range(floor, 44):
                        v = dict(cell=cell, cut=10, warning=True, signal=0,
                                 reading=None, stock=cash, exits=world.exits(cell))
                        for a in prices:
                            g = base | dict(home=0, harvest=10-age, drive=fuel)
                            d = c.decide(v, g, "/" in a, a)
                            self.assertEqual(d["coverage"], "renewal")
                            choice = d["selected"]
                            rest = cash - prices[choice]
                            self.assertGreaterEqual(rest, 0)
                            if cell == 0 and age == 9 and choice == "collect":
                                self.assertEqual(g["bridge"], 11)
                                continue
                            x = cell
                            f = fuel
                            if choice == "service":
                                f = 12
                            elif choice in world.DELTAS and f:
                                x = v["exits"][choice]
                                f -= 1
                            away = x // 5 + x % 5
                            if away:
                                need = 11+2*away+5*(f < away)
                            elif not cell and choice == "collect":
                                need = 10
                            else:
                                need = max(2, 10-age)
                            self.assertGreaterEqual(rest-1, need, (v, a, d))

    def test_real_return_at_low_fuel_and_broken_source(self):
        m = c.Config(seed=202, stock=25)
        s = c.origin(m)
        # Perturb a private fixture at the boundary of the declared region.
        s.update(cell=0, drive=0, stock=25, weather=2)
        s["guard"].update(home=12, harvest=0, drive=0, coverage="renewal")
        s["deposits"][0] = 0
        s["sources"] = [12]
        self.assertEqual(cycle(m, s, "bad")["selected"], "service")
        for _ in range(15):
            cycle(m, s, "bad")
        self.assertEqual(s["cell"], 12)
        self.assertGreater(s["earned"], 0)
        s = c.origin(m)
        s["guard"].update(home=12, harvest=-9)
        s["deposits"][12] = 0
        with self.assertRaisesRegex(ValueError, "source assumption"):
            cycle(m, s, "bad")

    def test_integrated_independent_ledger(self):
        m = c.Config(seed=302, stock=20)
        s = c.origin(m)
        rates = dict(wait=0, north=1, south=1, east=1, west=1, scan=1, collect=2,
                     service=4, assemble=8, probe=1, maintain=4)
        cost = earnings = paid = 0
        due = {}
        for t in range(1000):
            earnings += due.get(t, 0)
            paid = s["network"]["packets"] * 2
            funded = m.stock + earnings + paid > cost
            c.transition(m, s, {"op": "open"})
            self.assertEqual(s["phase"] == "ready", funded)
            cost += int(funded)
            if funded:
                packet = asdict(boundary.project(m, s))
                c.transition(m, s, {"op": "propose", "body": c.individuate.propose(packet)})
                self.assertEqual(s["reserved"], rates[s["claim"]["body"]["action"].split("/")[0]])
            e = c.transition(m, s, {"op": "apply", "claim": s["claim"]["id"] if funded else None})
            if e["kind"] == "loaded":
                due[t+2] = 12
            cost += rates[(e["action"] or "wait").split("/")[0]]
            self.assertEqual((cost, earnings, paid), (s["spent"], s["earned"], s["network"]["paid"]))
            self.assertEqual(s["stock"], m.stock + earnings + paid - cost)
        self.assertEqual(s["guard"]["external"], 0)
        self.assertGreater(s["guard"]["recoveries"], 0)
