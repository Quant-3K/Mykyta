"""Shared durable history for the four existing research profiles."""
from contextlib import contextmanager
from dataclasses import asdict
import json
from pathlib import Path
import sqlite3

from . import driver, explorer, mind, individuate
from .model import encode, digest
from .store import Bench
from .world import World
from .reflect import Reflect
from .boundary import Boundary
from .conformance import Governed
from .maintenance import Maintenance
from . import upkeep
from .uncertainty import Uncertainty
from . import hypotheses
from .selfmodel import Causal
from . import causal
from .contingent import Contingent
from . import exploration
from .reflection7 import Reflective
from . import strategy

PROFILES = {1: (Bench, driver.propose), 2: (World, explorer.propose),
            3: (Reflect, mind.propose), 4: (Boundary, individuate.propose),
            46: (Governed, individuate.propose), 5: (Maintenance, upkeep.propose),
            55: (Uncertainty, hypotheses.propose), 6: (Causal, causal.propose),
            65: (Contingent, exploration.propose), 7: (Reflective, strategy.propose)}
FORMAT = 45
EVERY = 128


def require(ok, why):
    if not ok:
        raise ValueError(why)


def unpack(raw):
    obj = json.loads(raw)
    schema = obj.get("schema")
    require(type(schema) is int and schema in PROFILES, "Unknown profile")
    cls, driver_fn = PROFILES[schema]
    m = cls.config_type(**obj)
    require(encode(asdict(m)) == raw, "Noncanonical or partial configuration")
    return cls, driver_fn, m


def existing(path, writable=False):
    uri = Path(path).resolve().as_uri() + ("?mode=rw" if writable else "?mode=ro")
    return sqlite3.connect(uri, uri=True, isolation_level=None, timeout=10)


@contextmanager
def fresh(path):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch(exist_ok=False)
    try:
        yield path
    except BaseException:
        path.unlink(missing_ok=True)
        raise


class Track:
    def __init__(self, path, *, audit=False, readonly=False):
        self.db = existing(path, not readonly)
        try:
            self.db.execute("PRAGMA synchronous=FULL")
            self.db.execute("BEGIN")
            require(self.db.execute("PRAGMA user_version").fetchone()[0] == FORMAT,
                    "Use import for a legacy database")
            manifests = self.db.execute("SELECT body,root FROM manifest").fetchmany(2)
            require(len(manifests) == 1, "Expected exactly one manifest")
            raw, self.root = manifests[0]
            self.engine, self.driver, self.m = unpack(raw)
            require(self.root == digest(asdict(self.m)), "Manifest mismatch")
            self.verify(full=audit)
            self.db.commit()
        except BaseException:
            self.close()
            raise

    @classmethod
    def create(cls, path, manifest):
        raw = encode(asdict(manifest))
        engine, _, m = unpack(raw)
        key = digest(asdict(m))
        with fresh(path):
            db = existing(path, True)
            try:
                db.executescript("""
                    BEGIN IMMEDIATE;
                    PRAGMA user_version=45;
                    CREATE TABLE manifest(body TEXT,root TEXT);
                    CREATE TABLE events(seq INTEGER PRIMARY KEY,cmd TEXT,event TEXT,chain TEXT);
                    CREATE TABLE points(seq INTEGER PRIMARY KEY,state TEXT,chain TEXT,seal TEXT);
                    CREATE TABLE head(id INTEGER PRIMARY KEY CHECK(id=1),seq INTEGER,state TEXT,chain TEXT);
                """)
                state = encode(engine.origin(m))
                db.execute("INSERT INTO manifest VALUES(?,?)", (raw, key))
                db.execute("INSERT INTO head VALUES(1,0,?,?)", (state, key))
                db.execute("INSERT INTO points VALUES(0,?,?,?)", (state, key, digest([0,state,key])))
                db.commit()
            finally:
                db.close()
            return cls(path, audit=True)

    def close(self):
        self.db.close()

    def __enter__(self):
        return self

    def __exit__(self, *args):
        self.close()

    def snapshot(self):
        row = self.db.execute("SELECT seq,state,chain FROM head WHERE id=1").fetchone()
        require(row is not None, "Missing committed head")
        seq, raw, chain = row
        return seq, json.loads(raw), chain

    def verify(self, full=True):
        end, final, expected = self.snapshot()
        if full:
            require(self.db.execute("PRAGMA quick_check").fetchall() == [("ok",)], "SQLite check failed")
            require(self.db.execute("SELECT COUNT(*) FROM manifest").fetchone()[0] == 1,
                    "Expected exactly one manifest")
            require(self.db.execute("SELECT COUNT(*) FROM events").fetchone()[0] == end,
                    "Unexpected event count")
            require(self.db.execute("SELECT COUNT(*) FROM points").fetchone()[0]
                    == 1 + final["cut"] // EVERY, "Unexpected checkpoint count")
        point = self.db.execute(
            "SELECT * FROM points ORDER BY seq " + ("ASC" if full else "DESC") + " LIMIT 1"
        ).fetchone()
        require(point is not None, "Missing checkpoint")
        seq, raw, chain, seal = point
        require(seal == digest([seq, raw, chain]), "Checkpoint damaged")
        state = json.loads(raw)
        if not seq:
            require(chain == self.root and raw == encode(self.engine.origin(self.m)), "Invalid origin")
        else:
            require(not full and self.db.execute("SELECT chain FROM events WHERE seq=?", (seq,)).fetchone() == (chain,),
                    "Checkpoint mismatch")
        for n, cmd, event, stored, cp, check, stamp in self.db.execute(
            "SELECT e.seq,e.cmd,e.event,e.chain,p.state,p.chain,p.seal FROM events e "
            "LEFT JOIN points p ON e.seq=p.seq WHERE e.seq>? ORDER BY e.seq", (seq,)):
            require(n == seq + 1, "Missing transition")
            seq = n
            command = json.loads(cmd)
            result = self.engine.transition(self.m, state, command)
            chain = digest([chain, seq, command, result, state])
            require(chain == stored and encode(result) == event, "Event replay failed")
            checkpoint = state["phase"] == "opening" and state["cut"] % EVERY == 0
            require(checkpoint == (cp is not None), "Checkpoint gap")
            if checkpoint:
                require(check == chain and cp == encode(state) and stamp == digest([seq,cp,check]),
                        "Checkpoint replay failed")
        require(seq == end and expected == chain and encode(state) == encode(final), "Head diverged")
        require(self.db.execute("SELECT MAX(seq) FROM points").fetchone()[0] <= end, "Future checkpoint")
        return chain

    @contextmanager
    def writer(self):
        self.db.execute("BEGIN IMMEDIATE")
        try:
            yield
            self.db.commit()
        except BaseException:
            self.db.rollback()
            raise

    def append(self, seq, state, chain, command):
        event = self.engine.transition(self.m, state, command)
        seq += 1
        chain = digest([chain, seq, command, event, state])
        self.db.execute("INSERT INTO events VALUES(?,?,?,?)", (seq, encode(command), encode(event), chain))
        if state["phase"] == "opening" and state["cut"] % EVERY == 0:
            raw = encode(state)
            self.db.execute("INSERT INTO points VALUES(?,?,?,?)", (seq, raw, chain, digest([seq,raw,chain])))
        return seq, chain, event

    def save(self, seq, state, chain):
        self.db.execute("UPDATE head SET seq=?,state=?,chain=? WHERE id=1", (seq,encode(state),chain))

    def command(self, state, driver_fn):
        phase = state["phase"]
        require(phase != "terminal", "Terminal")
        if phase == "opening":
            return {"op": "open"}
        if phase == "ready":
            return {"op": "propose", "body": driver_fn(asdict(self.engine.project(self.m, state)))}
        return {"op": "apply", "claim": state["claim"]["id"] if state["claim"] else None}

    def run(self, cuts, batch=32):
        require(type(batch) is int and 1 <= batch <= 128 and type(cuts) is int and cuts >= 0,
                "Invalid horizon or batch")
        while cuts:
            with self.writer():
                seq, state, chain = self.snapshot()
                start = state["cut"]
                stop = start + min(cuts, batch)
                while state["cut"] < stop and state["phase"] != "terminal":
                    command = self.command(state, self.driver)
                    seq, chain, _ = self.append(seq, state, chain, command)
                self.save(seq, state, chain)
                cuts -= state["cut"] - start
                if state["phase"] == "terminal":
                    break
        return self.snapshot()

    def step(self, driver_fn):
        seq, state, _ = self.snapshot()
        cmd = self.command(state, driver_fn)
        with self.writer():
            n, state, chain = self.snapshot()
            require(seq == n, "Stale proposal")
            n, chain, event = self.append(n, state, chain, cmd)
            self.save(n, state, chain)
            return event

    def history(self):
        end = self.snapshot()[0]
        seq, raw = self.db.execute("SELECT seq,state FROM points WHERE seq<=? ORDER BY seq DESC LIMIT 1",
                                   (max(0,end-180),)).fetchone()
        state = json.loads(raw)
        rows = [[state["cut"],state["stock"],state["cell"],state["last"],None]]
        for cmd, in self.db.execute("SELECT cmd FROM events WHERE seq>? AND seq<=? ORDER BY seq", (seq,end)):
            result = self.engine.transition(self.m, state, json.loads(cmd))
            if state["phase"] == "opening":
                rows.append([state["cut"],state["stock"],state["cell"],state["last"],result.get("action")])
        return rows[-60:][::-1]


def convert(source, target):
    """Read a consistent legacy snapshot. Never open the source for writing."""
    old = existing(source)
    try:
        old.execute("BEGIN")
        row = old.execute("SELECT body,head FROM config WHERE id=1").fetchone()
        require(row is not None, "Missing legacy configuration")
        raw, head = row
        _, _, m = unpack(raw)
        track = Track.create(target, m)
        try:
            with track, track.writer():
                seq, state, chain = track.snapshot()
                count = 0
                for n, cmd, event, checkpoint, stored in old.execute("SELECT * FROM journal ORDER BY seq"):
                    require(n == count, "Legacy journal gap")
                    if n:
                        seq, chain, result = track.append(seq, state, chain, json.loads(cmd))
                        require(encode(result) == event, "Legacy event differs")
                    else:
                        require(cmd == event == "{}", "Bad origin")
                    require(encode(state) == checkpoint and chain == stored, "Legacy divergence")
                    count += 1
                require(count > 0 and chain == head, "Incomplete legacy journal")
                track.save(seq, state, chain)
                track.verify()
        except BaseException:
            Path(target).unlink(missing_ok=True)
            raise
    finally:
        old.close()


def backup(source, target):
    with Track(source, audit=True, readonly=True) as t, fresh(target):
        db = existing(target, True)
        try:
            t.db.backup(db)
        finally:
            db.close()
        with Track(target, audit=True, readonly=True):
            pass
