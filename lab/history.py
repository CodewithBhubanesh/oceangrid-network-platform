"""Local history shared by one collector and the read-only API."""
from contextlib import contextmanager
import json
import sqlite3
import time

from model import RUN

DB = RUN/"history.sqlite3"
STALE_SECONDS = 30


class History:
    def __init__(self, path=DB):
        self.path = path
        path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version > 1:
                raise RuntimeError("Newer OceanGrid history schema, upgrade the application first")
            if version == 1:
                return
            db.executescript("""
                BEGIN IMMEDIATE;
                CREATE TABLE IF NOT EXISTS runs (
                    id INTEGER PRIMARY KEY, started REAL NOT NULL, ended REAL,
                    state TEXT NOT NULL, mode TEXT NOT NULL, metadata TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS samples (
                    id INTEGER PRIMARY KEY, run_id INTEGER REFERENCES runs,
                    measured REAL NOT NULL, body TEXT NOT NULL);
                CREATE INDEX IF NOT EXISTS by_run ON samples(run_id, id);
                CREATE TABLE IF NOT EXISTS incidents (
                    id INTEGER PRIMARY KEY, run_id INTEGER REFERENCES runs,
                    name TEXT NOT NULL, opened REAL NOT NULL, resolved REAL,
                    opened_provider TEXT, resolved_provider TEXT);
                CREATE UNIQUE INDEX IF NOT EXISTS open_per_alert
                    ON incidents(run_id,name) WHERE resolved IS NULL;
                PRAGMA user_version=1;
                COMMIT;
            """)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        try:
            with db:
                db.execute("PRAGMA foreign_keys=ON")
                yield db
        finally:
            db.close()

    def start(self, mode, metadata):
        with self.connect() as db:
            # Only reached after acquiring the exclusive lab. Never infer a recovery.
            db.execute("UPDATE runs SET state='interrupted' WHERE state='running'")
            return db.execute("INSERT INTO runs(started,state,mode,metadata) VALUES (?,'running',?,?)",
                              (time.time(), mode, json.dumps(metadata))).lastrowid

    def finish(self, run, state):
        with self.connect() as db:
            db.execute("UPDATE runs SET state=?,ended=? WHERE id=? AND state='running'",
                       (state, time.time(), run))

    def record(self, run, sample):
        body = json.dumps(sample, allow_nan=False)
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if not db.execute("SELECT id FROM runs WHERE id=? AND state='running'", (run,)).fetchone():
                raise ValueError("inactive collection run")
            key = db.execute("INSERT INTO samples(run_id,measured,body) VALUES (?,?,?)",
                             (run, sample["measured"], body)).lastrowid
            db.execute("DELETE FROM samples WHERE id<=?", (key-2000,))
            # Missing Alertmanager data is unknown, never an all-clear.
            if sample["alerts"] is None:
                return
            active = set(sample["alerts"])
            opened = {r[0] for r in db.execute(
                "SELECT name FROM incidents WHERE run_id=? AND resolved IS NULL", (run,))}
            for name in active-opened:
                db.execute("""INSERT INTO incidents(run_id,name,opened,opened_provider)
                              VALUES (?,?,?,?)""", (run, name, sample["observed"], sample["provider"]))
            for name in opened-active:
                db.execute("""UPDATE incidents SET resolved=?,resolved_provider=?
                              WHERE run_id=? AND name=? AND resolved IS NULL""",
                           (sample["observed"], sample["provider"], run, name))

    def status(self):
        with self.connect() as db:
            row = db.execute("""SELECT r.id,r.state,r.mode,s.body FROM runs r
                LEFT JOIN samples s ON s.id=(SELECT MAX(id) FROM samples WHERE run_id=r.id)
                ORDER BY r.id DESC LIMIT 1""").fetchone()
        last = json.loads(row["body"]) if row and row["body"] else None
        age = round(time.time()-last["measured"], 3) if last else None
        live = False
        if not row or row["state"] != "running":
            health = "offline"
        elif not last:
            health = "starting"
        elif not 0 <= age <= STALE_SECONDS:
            health = "stale"
        else:
            live = True
            health = last["health"]
        return {"run_id": row["id"] if row else None, "state": row["state"] if row else "empty",
                "mode": row["mode"] if row else None, "live": live, "health": health,
                "age_seconds": age, "last_sample": last}

    def runs(self, limit):
        with self.connect() as db:
            return [{**dict(r), "metadata": json.loads(r["metadata"])}
                    for r in db.execute("SELECT * FROM runs ORDER BY id DESC LIMIT ?", (limit,))]

    def samples(self, limit, run=None):
        with self.connect() as db:
            rows = db.execute("""SELECT run_id, body FROM samples WHERE (? IS NULL OR run_id=?)
                               ORDER BY id DESC LIMIT ?""", (run, run, limit))
            return [{"run_id": r["run_id"], **json.loads(r["body"])} for r in rows]

    def incidents(self, limit, run=None):
        with self.connect() as db:
            rows = db.execute("""SELECT i.*, CASE WHEN resolved IS NOT NULL THEN 'resolved'
                    WHEN r.state='running' THEN 'open' ELSE 'unconfirmed' END AS state
                    FROM incidents i JOIN runs r ON r.id=i.run_id WHERE (? IS NULL OR run_id=?)
                    ORDER BY i.id DESC LIMIT ?""", (run, run, limit))
            return [dict(r) for r in rows]
