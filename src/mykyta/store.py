"""One SQLite writer at a time. Private checkpoints and semantic replay."""
from dataclasses import asdict
import json
import sqlite3

from .model import Manifest, advance, digest, encode, initial, observe


class Bench:
    config_type = Manifest
    origin = staticmethod(initial)
    transition = staticmethod(advance)
    project = staticmethod(observe)

    def __init__(self, path, manifest=None):
        self.db = sqlite3.connect(path, isolation_level=None, timeout=10)
        try:
            if self.db.execute("PRAGMA user_version").fetchone()[0] != 0:
                raise ValueError("Use the integrated launcher for this file")
            self.db.execute("PRAGMA synchronous=FULL")
            self.db.execute("BEGIN IMMEDIATE")
            tables = {r[0] for r in self.db.execute(
                "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%'")}
            if tables and tables != {"config", "journal"}:
                raise ValueError("Not a legacy Mykyta database")
            self.db.execute("CREATE TABLE IF NOT EXISTS config(id INTEGER PRIMARY KEY CHECK(id=1), body TEXT NOT NULL, head TEXT NOT NULL)")
            self.db.execute("CREATE TABLE IF NOT EXISTS journal(seq INTEGER PRIMARY KEY, cmd TEXT, event TEXT, state TEXT, chain TEXT)")
            row = self.db.execute("SELECT body FROM config").fetchone()
            if not row:
                if tables:
                    raise ValueError("Missing run configuration")
                self.m = manifest or self.config_type()
                if type(self.m) is not self.config_type:
                    raise ValueError('Wrong bench type')
                body = asdict(self.m)
                self.db.execute("INSERT INTO config VALUES(1,?,?)", (encode(body), digest(body)))
                self.db.execute("INSERT INTO journal VALUES(0,'{}','{}',?,?)",
                                (encode(self.origin(self.m)), digest(body)))
            else:
                self.m = self.config_type(**json.loads(row[0]))
                if manifest is not None and self.m != manifest:
                    raise ValueError("Manifest mismatch")
            self.verify()
            self.db.commit()
        except BaseException:
            self.db.rollback()
            self.db.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.db.close()

    def snapshot(self):
        seq, state, chain = self.db.execute(
            "SELECT seq,state,chain FROM journal ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        return seq, json.loads(state), chain

    def verify(self):
        state = self.origin(self.m)
        chain = digest(asdict(self.m))
        count = 0
        for seq, raw, event, checkpoint, stored in self.db.execute(
                "SELECT * FROM journal ORDER BY seq"):
            if seq != count:
                raise ValueError("Journal gap")
            if seq:
                command = json.loads(raw)
                actual = self.transition(self.m, state, command)
                chain = digest([chain, seq, command, actual, state])
                if encode(actual) != event:
                    raise ValueError("Event mismatch")
            elif raw != "{}" or event != "{}":
                raise ValueError("Bad origin")
            if encode(state) != checkpoint or chain != stored:
                raise ValueError("Replay divergence")
            count += 1
        if not count:
            raise ValueError("Missing origin")
        if self.db.execute("SELECT head FROM config").fetchone()[0] != chain:
            raise ValueError("Journal head mismatch")
        return chain

    def _commit(self, version, command, before_commit=None):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            seq, state, prev = self.snapshot()
            if seq != version:
                raise ValueError("Stale version")
            event = self.transition(self.m, state, command)
            chain = digest([prev, seq + 1, command, event, state])
            self.db.execute("INSERT INTO journal VALUES(?,?,?,?,?)",
                            (seq + 1, encode(command), encode(event), encode(state), chain))
            self.db.execute("UPDATE config SET head=? WHERE id=1", (chain,))
            if before_commit:
                before_commit()
            self.db.commit()
            return event
        except BaseException:
            self.db.rollback()
            raise

    def open_cut(self, version):
        return self._commit(version, {"op": "open"})

    def submit(self, version, body):
        return self._commit(version, {"op": "propose", "body": body})

    def apply(self, version, claim_id):
        return self._commit(version, {"op": "apply", "claim": claim_id})

    def step(self, driver):
        seq, state, _ = self.snapshot()
        if state["phase"] == "opening":
            return self.open_cut(seq)
        if state["phase"] == "ready":
            return self.submit(seq, driver(asdict(self.project(self.m, state))))
        if state["phase"] == "terminal":
            raise ValueError("Terminal run")
        return self.apply(seq, state["claim"]["id"] if state["claim"] else None)
