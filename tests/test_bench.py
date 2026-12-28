from concurrent.futures import ThreadPoolExecutor
from dataclasses import asdict
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from src.mykyta.driver import propose
from src.mykyta.model import Manifest, observe
from src.mykyta.store import Bench


class BenchTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.path = Path(temp.name) / "test.sqlite"

    def test_genesis_guard(self):
        for config in (dict(stock=True), dict(delay=0), dict(run="QT-MYK-0001")):
            with self.assertRaises(ValueError):
                Manifest(**config)
        with Bench(self.path):
            pass
        with self.assertRaises(ValueError):
            Bench(self.path, Manifest(stock=9))

    def test_every_commit_boundary(self):
        history = []
        with Bench(":memory:") as b:
            for _ in range(18):
                b.step(propose)
                history.append(b.snapshot())
            state = history[-1][1]
            self.assertEqual((state["stock"], state["paid"], state["delivered"]), (11, 2, 3))
            self.assertEqual(state["pending"][0]["due"], 6)
        for expected in history:
            with Bench(self.path) as b:
                b.step(propose)
                self.assertEqual(expected, b.snapshot())
                self.assertEqual(b.verify(), expected[2])

    def test_reject_stale_forged_and_duplicate(self):
        with Bench(self.path) as b:
            b.open_cut(0)
            original = b.snapshot()
            p = propose(asdict(observe(b.m, original[1])))
            for altered in (dict(cut=-1), dict(job="other"), dict(payment=999),
                            dict(cut=False), dict(run="BENCH-other")):
                with self.assertRaises(ValueError):
                    b.submit(1, p | altered)
                self.assertEqual(b.snapshot(), original)
            claim = b.submit(1, p)["claim"]["id"]
            with self.assertRaises(ValueError):
                b.apply(2, "forged")
            b.apply(2, claim)
            with self.assertRaises(ValueError):
                b.apply(2, claim)
            with self.assertRaises(ValueError):
                b.apply(3, claim)
            self.assertEqual(b.snapshot()[1]["delivered"], 1)

    def test_refusal_and_terminal(self):
        with Bench(self.path, Manifest(stock=2)) as b:
            b.open_cut(0)
            self.assertEqual(b.step(propose)["kind"], "unaffordable")
            b.step(propose)
            self.assertEqual(b.snapshot()[1]["drift"], 1)
            b.step(propose)
            b.step(lambda v: propose(v) | {"action": "mint"})
            b.step(propose)
            self.assertEqual(b.step(propose)["kind"], "terminal")
            self.assertEqual(b.snapshot()[1]["incidents"], 2)
            with self.assertRaises(ValueError):
                b.step(propose)

    def test_no_borrowing_or_double_credit(self):
        with Bench(self.path, Manifest(stock=4)) as b:
            for _ in range(3):
                b.step(propose)
            self.assertEqual(b.snapshot()[1]["stock"], 0)
            self.assertEqual(b.step(propose)["kind"], "blocked")
            b.step(propose)
            self.assertEqual(len(b.step(propose)["settled"]), 1)
            self.assertEqual(b.snapshot()[1]["stock"], 6)
            with self.assertRaises(ValueError):
                b.open_cut(6)

    def test_competing_writers(self):
        with Bench(self.path) as b:
            b.open_cut(0)
        def attempt(_):
            with Bench(self.path) as b:
                try:
                    b.submit(1, dict(run=b.m.run, cut=0, job="job-0", action="deliver"))
                    return 1
                except ValueError:
                    return 0
        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertEqual(sum(pool.map(attempt, range(2))), 1)
        with Bench(self.path) as b:
            self.assertEqual(b.snapshot()[1]["reserved"], 3)

    def test_private_cause_noninterference(self):
        def transcript(fault):
            log = []
            with Bench(":memory:", Manifest(fault=fault)) as b:
                for _ in range(18):
                    b.step(lambda v: log.append(v) or propose(v))
            return log
        a = transcript("sensor")
        self.assertEqual(a, transcript("beacon"))
        self.assertEqual(len(a), 6)
        self.assertEqual(set(a[0]), {"run", "cut", "stock", "job", "signal"})

    def test_process_loss_during_effect(self):
        with Bench(self.path) as b:
            b.step(propose)
            b.step(propose)
            prepared = b.snapshot()
        code = """
import os, sys
from src.mykyta.store import Bench
b = Bench(sys.argv[1])
claim = b.snapshot()[1]['claim']['id']
b._commit(2, {'op': 'apply', 'claim': claim}, lambda: os._exit(42))
"""
        result = subprocess.run([sys.executable, "-c", code, str(self.path)], timeout=20)
        self.assertEqual(result.returncode, 42)
        with Bench(self.path) as b:
            self.assertEqual(b.snapshot(), prepared)
            b.step(propose)
            self.assertEqual(b.snapshot()[1]["delivered"], 1)

    def test_corrupt_receipt(self):
        with Bench(self.path) as b:
            for _ in range(7):
                b.step(propose)
            b.db.execute("UPDATE journal SET event='{}' WHERE seq=7")
        with self.assertRaises(ValueError):
            Bench(self.path)

    def test_real_driver_restart(self):
        cmd = [sys.executable, "-m", "src.mykyta", "--db", str(self.path)]
        for n in ("3", "3", "0"):
            out = subprocess.check_output(cmd + ["--cuts", n], text=True, timeout=40)
            self.assertIn("replay verified", out)
        with Bench(self.path) as b:
            self.assertEqual(b.snapshot()[1]["stock"], 11)

    def test_truncated_tail(self):
        with Bench(self.path) as b:
            b.step(propose)
            b.db.execute("DELETE FROM journal WHERE seq=1")
        with self.assertRaisesRegex(ValueError, "head mismatch"):
            Bench(self.path)
