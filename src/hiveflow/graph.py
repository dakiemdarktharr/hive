"""Single-host durable authority. All peers receive the same operations and grants."""
import json
import sqlite3
import time
from contextlib import contextmanager
from .common import canonical, digest


class StaleRevision(RuntimeError):
    pass


class Graph:
    KINDS = {"goal", "task", "claim", "evidence", "conflict", "decision", "artifact"}

    def __init__(self, path):
        self.path = str(path)
        with self.connection() as db:
            db.executescript("""
            PRAGMA journal_mode=WAL;
            CREATE TABLE IF NOT EXISTS nodes(
              id TEXT PRIMARY KEY, kind TEXT NOT NULL, revision INTEGER NOT NULL,
              payload TEXT NOT NULL, owner TEXT, epoch INTEGER NOT NULL DEFAULT 0,
              expires REAL NOT NULL DEFAULT 0, status TEXT NOT NULL DEFAULT 'ready');
            CREATE TABLE IF NOT EXISTS events(
              seq INTEGER PRIMARY KEY AUTOINCREMENT, node TEXT, peer TEXT,
              operation TEXT, body TEXT, previous TEXT, hash TEXT);
            """)

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        try:
            yield db
            db.commit()
        except BaseException:
            db.rollback()
            raise
        finally:
            db.close()

    def _event(self, db, node, peer, operation, body):
        last = db.execute("SELECT hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
        previous = last[0] if last else "0" * 64
        event = dict(node=node, peer=peer, operation=operation, body=body, previous=previous)
        db.execute("INSERT INTO events(node,peer,operation,body,previous,hash) VALUES(?,?,?,?,?,?)",
                   (node, peer, operation, canonical(body), previous, digest(event)))

    def create(self, node, kind, payload, peer):
        if kind not in self.KINDS:
            raise ValueError(kind)
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("INSERT INTO nodes(id,kind,revision,payload) VALUES(?,?,0,?)",
                       (node, kind, canonical(payload)))
            self._event(db, node, peer, "create", {"kind": kind, "payload": payload})

    def get(self, node):
        with self.connection() as db:
            row = db.execute("SELECT * FROM nodes WHERE id=?", (node,)).fetchone()
        if row is None:
            raise KeyError(node)
        out = dict(row)
        out["payload"] = json.loads(out["payload"])
        return out

    def claim(self, node, peer, ttl=60, now=None):
        now = time.time() if now is None else now
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM nodes WHERE id=?", (node,)).fetchone()
            if row is None or row["status"] == "done":
                return None
            if row["owner"] is not None and row["expires"] > now:
                return None
            epoch = row["epoch"] + 1
            db.execute("UPDATE nodes SET owner=?,epoch=?,expires=? WHERE id=?",
                       (peer, epoch, now + ttl, node))
            self._event(db, node, peer, "claim", {"epoch": epoch, "expires": now + ttl})
            return {"node": node, "peer": peer, "epoch": epoch, "revision": row["revision"]}

    def commit(self, lease, payload, done=True, now=None):
        now = time.time() if now is None else now
        with self.connection() as db:
            db.execute("BEGIN IMMEDIATE")
            updated = db.execute("""UPDATE nodes SET payload=?, revision=revision+1,
               status=?,owner=NULL,expires=0 WHERE id=? AND owner=? AND epoch=?
               AND revision=? AND expires>?""",
               (canonical(payload), "done" if done else "ready", lease["node"], lease["peer"],
                lease["epoch"], lease["revision"], now))
            if updated.rowcount != 1:
                raise StaleRevision("Expired/replaced lease or revised state; effect was not committed")
            self._event(db, lease["node"], lease["peer"], "commit", payload)

    def audit(self):
        previous = "0" * 64
        with self.connection() as db:
            rows = db.execute("SELECT * FROM events ORDER BY seq").fetchall()
        for row in rows:
            event = {k: row[k] for k in ("node", "peer", "operation", "previous")}
            event["body"] = json.loads(row["body"])
            if row["previous"] != previous or digest(event) != row["hash"]:
                raise ValueError(f"Event chain damaged at {row['seq']}")
            previous = row["hash"]
        return {"events": len(rows), "head": previous}
