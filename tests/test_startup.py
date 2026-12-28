import sqlite3
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from src.mykyta.track import Track
from src.mykyta.boundary import Config
from src.mykyta.world import World


class Startup(unittest.TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "history.sqlite"

    def cli(self, action, *args):
        return subprocess.run([sys.executable, "-m", "src.mykyta.platform", action,
                               str(self.path), *args], capture_output=True, text=True, timeout=12)

    def test_missing_audit_is_actionable(self):
        result = self.cli("audit")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Missing history", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self.path.exists())

    def test_invalid_open_does_not_create(self):
        result = self.cli("open", "--profile", "1")
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.path.exists())

    def test_profile_guard_preserves_existing_history(self):
        self.assertEqual(self.cli("new", "--profile", "1").returncode, 0)
        data = self.path.read_bytes()
        result = self.cli("run", "--profile", "4", "--cuts", "1")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("requested 4", result.stderr)
        self.assertEqual(data, self.path.read_bytes())

    def test_reject_foreign_database(self):
        conn = sqlite3.connect(self.path)
        conn.execute("CREATE TABLE other_data(test INTEGER)")
        conn.close()
        data = self.path.read_bytes()
        with self.assertRaises(ValueError):
            World(self.path)
        self.assertEqual(data, self.path.read_bytes())

    def test_audit_rejects_extra_records(self):
        for sql in ("INSERT INTO manifest SELECT * FROM manifest",
                    "INSERT INTO events VALUES(0,'{}','{}','bad')",
                    "DELETE FROM points", "DELETE FROM head"):
            with self.subTest(sql=sql):
                with Track.create(self.path, Config()) as t:
                    t.run(3)
                    t.db.execute(sql)
                with self.assertRaises(ValueError):
                    Track(self.path, audit=True, readonly=True)
                self.path.unlink()
