from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest

from src.mykyta.track import PROFILES, Track, backup, convert
from src.mykyta.boundary import Config
from src.mykyta.observatory import cycle, report


class Integration(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "history with spaces.sqlite"
        self.other = self.path.with_name("copy.sqlite")

    def test_all_profiles_and_batch_sizes(self):
        for profile, (engine, driver) in PROFILES.items():
            with self.subTest(profile=profile):
                with engine(":memory:") as ref:
                    for _ in range(149):
                        if cycle(ref, driver)["phase"] == "terminal":
                            break
                    expected = ref.snapshot()
                for batch in (1, 32, 128):
                    with Track.create(self.path, engine.config_type()) as t:
                        self.assertEqual(t.run(149, batch), expected)
                        self.assertEqual(t.verify(), expected[2])
                    with Track(self.path) as t:
                        self.assertEqual(t.snapshot(), expected)
                        if profile > 1:
                            rows = report(t)["history"]
                            self.assertEqual(rows[0][:2], [expected[1]["cut"],expected[1]["stock"]])
                            self.assertLessEqual(len(rows), 60)
                    self.path.unlink()

    def test_import_read_only_and_continue_prepared(self):
        for engine, driver in PROFILES.values():
            with engine(self.path) as old:
                for _ in range(4):
                    cycle(old, driver)
                old.step(driver)
                old.step(driver)
                state = old.snapshot()
            original = self.path.read_bytes()
            convert(self.path, self.other)
            self.assertEqual(original, self.path.read_bytes())
            with Track(self.other) as t, engine(self.path) as ref:
                self.assertEqual(state, t.snapshot())
                cycle(ref, driver)
                self.assertEqual(t.run(1), ref.snapshot())
            self.other.unlink()
            self.path.unlink()

    def test_import_rejects_bad_history(self):
        with PROFILES[4][0](self.path) as old:
            old.step(PROFILES[4][1])
            old.db.execute("UPDATE journal SET event='{}' WHERE seq=1")
        with self.assertRaises(ValueError):
            convert(self.path, self.other)
        self.assertFalse(self.other.exists())

    def test_copy_and_refuse_overwrite(self):
        with Track.create(self.path, Config()) as t:
            expected = t.run(4)
        backup(self.path, self.other)
        with self.assertRaises(FileExistsError):
            backup(self.path, self.other)
        with self.assertRaises(ValueError):
            PROFILES[4][0](self.path)
        with Track(self.other, audit=True) as t:
            self.assertEqual(expected, t.snapshot())
            t.run(1)
        with Track(self.path) as original:
            self.assertEqual(original.snapshot(), expected)

    def test_stale_interactive_writer(self):
        with Track.create(self.path, Config()) as t, Track(self.path) as competitor:
            t.step(t.driver)
            def race(view):
                competitor.run(1)
                return t.driver(view)
            with self.assertRaisesRegex(ValueError, "Stale"):
                t.step(race)
            self.assertEqual(t.snapshot()[1]["cut"],1)
            t.verify()

    def test_kill_mid_batch(self):
        with Track.create(self.path, Config()) as t:
            original = t.run(4)
        code = """
import os, sys
from src.mykyta.track import Track
t = Track(sys.argv[1])
choose = t.driver
def crash(view):
    if view["observation"]["cut"] == 7:
        os._exit(42)
    return choose(view)
t.driver = crash
t.run(10)
"""
        self.assertEqual(subprocess.run([sys.executable,"-c",code,str(self.path)],timeout=30).returncode,42)
        with Track(self.path, audit=True) as t:
            self.assertEqual(t.snapshot(), original)

    def test_checkpoint_scope(self):
        with Track.create(self.path, Config(stock=800)) as t:
            t.run(141)
            count = t.db.execute("SELECT COUNT(*) FROM points").fetchone()[0]
            self.assertEqual(count, 2)
            t.db.execute("UPDATE events SET event='{}' WHERE seq=1")
        with Track(self.path):
            pass  # quick recovery trusts the sealed checkpoint
        with self.assertRaises(ValueError):
            Track(self.path, audit=True)
        with self.assertRaises(ValueError):
            backup(self.path, self.other)

    def test_bad_checkpoint_and_tail(self):
        for table in ("points","head"):
            with Track.create(self.path, Config()) as t:
                t.run(3)
                t.db.execute("UPDATE " + table + " SET state='{}'")
            with self.assertRaises(ValueError):
                Track(self.path)
            self.path.unlink()

    def test_common_cli(self):
        def call(action, *flags):
            return json.loads(subprocess.check_output(
                [sys.executable,"-m","src.mykyta.platform",action,str(self.path),*flags],timeout=30))
        self.assertEqual(call("new")["profile"],4)
        result = call("run","--cuts","12")
        self.assertEqual(result["cut"],12)
        self.assertEqual(call("audit")["digest"],result["digest"])
        self.assertEqual(call("show")["digest"],result["digest"])
