"""E02-E04: real worker processes over synthetic timed jobs on one Colab VM.

Jobs emulate tool waiting using sleep, not LLM reasoning. Both topologies use the same
transactional queue, fencing, leases, polling interval and recovery controller. Centralized
dispatchers assign ready work to idle workers; peer workers claim it themselves.
"""
import json
import multiprocessing as mp
import os
import random
import sqlite3
import statistics
import time
import resource
from contextlib import contextmanager
from pathlib import Path
from .common import atomic_json, canonical, digest, platform_record, require_colab, source_manifest


class Queue:
    def __init__(self, path):
        self.path = str(path)

    @contextmanager
    def db(self):
        connection = sqlite3.connect(self.path, timeout=.05)
        connection.row_factory = sqlite3.Row
        try:
            yield connection
            connection.commit()
        except BaseException:
            connection.rollback()
            raise
        finally:
            connection.close()

    def initialize(self, jobs, workers):
        with self.db() as db:
            db.executescript("""
              PRAGMA journal_mode=WAL;
              CREATE TABLE jobs(id INTEGER PRIMARY KEY, duration REAL, state TEXT DEFAULT 'ready',
                owner TEXT, epoch INTEGER DEFAULT 0, expires REAL DEFAULT 0, result TEXT, attempt INTEGER DEFAULT 0);
              CREATE TABLE deps(job INTEGER, parent INTEGER);
              CREATE TABLE workers(id TEXT PRIMARY KEY, heartbeat REAL, busy INTEGER DEFAULT 0);
              CREATE TABLE events(seq INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, actor TEXT, kind TEXT, body TEXT);
              CREATE TABLE effects(job INTEGER PRIMARY KEY, body TEXT);
            """)
            for job in jobs:
                db.execute("INSERT INTO jobs(id,duration) VALUES(?,?)", (job["id"], job["duration"]))
                db.executemany("INSERT INTO deps VALUES(?,?)", [(job["id"], p) for p in job["parents"]])
            db.executemany("INSERT INTO workers VALUES(?,0,0)", [(f"peer-{i}",) for i in range(workers)])

    @staticmethod
    def event(db, actor, kind, body):
        db.execute("INSERT INTO events(ts,actor,kind,body) VALUES(?,?,?,?)",
                   (time.monotonic(), actor, kind, canonical(body)))

    def heartbeat(self, worker):
        with self.db() as db:
            db.execute("UPDATE workers SET heartbeat=? WHERE id=?", (time.monotonic(), worker))

    def claim(self, worker, lease_seconds, dispatcher=None):
        now = time.monotonic()
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            db.execute("UPDATE jobs SET state='ready',owner=NULL WHERE state IN ('assigned','running') AND expires<=?", (now,))
            current = db.execute("SELECT * FROM jobs WHERE owner=? AND state IN ('assigned','running')", (worker,)).fetchone()
            if current:
                return None
            row = db.execute("""SELECT j.* FROM jobs j WHERE j.state='ready' AND NOT EXISTS(
              SELECT 1 FROM deps d JOIN jobs p ON d.parent=p.id WHERE d.job=j.id AND p.state!='done')
              ORDER BY j.id LIMIT 1""").fetchone()
            if row is None:
                return None
            state = "assigned" if dispatcher else "running"
            db.execute("UPDATE jobs SET state=?,owner=?,epoch=epoch+1,expires=?,attempt=attempt+1 WHERE id=?",
                       (state, worker, now + lease_seconds, row["id"]))
            self.event(db, dispatcher or worker, "assign" if dispatcher else "claim",
                       {"job": row["id"], "worker": worker, "epoch": row["epoch"] + 1})
            return {**dict(row), "owner": worker, "epoch": row["epoch"] + 1}

    def assigned(self, worker):
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            row = db.execute("SELECT * FROM jobs WHERE owner=? AND state='assigned' AND expires>?",
                             (worker, time.monotonic())).fetchone()
            if row:
                db.execute("UPDATE jobs SET state='running' WHERE id=?", (row["id"],))
                self.event(db, worker, "accept", {"job": row["id"]})
            return dict(row) if row else None

    def idle(self):
        with self.db() as db:
            return [r[0] for r in db.execute("""SELECT w.id FROM workers w WHERE heartbeat>? AND NOT EXISTS(
              SELECT 1 FROM jobs j WHERE j.owner=w.id AND j.state IN ('assigned','running') AND j.expires>?) ORDER BY w.id""",
              (time.monotonic() - 2, time.monotonic()))]

    def complete(self, job):
        # Effect and job completion share a transaction. This is a local guarantee only.
        with self.db() as db:
            db.execute("BEGIN IMMEDIATE")
            body = digest({"job": job["id"]})
            changed = db.execute("""UPDATE jobs SET state='done',result=? WHERE id=? AND owner=?
              AND epoch=? AND expires>? AND state='running'""",
              (body, job["id"], job["owner"], job["epoch"], time.monotonic())).rowcount
            if changed:
                db.execute("INSERT INTO effects(job,body) VALUES(?,?)", (job["id"], body))
            self.event(db, job["owner"], "complete" if changed else "stale_completion_rejected", {"job": job["id"]})
            return bool(changed)

    def counts(self):
        with self.db() as db:
            return dict(db.execute("SELECT state,COUNT(*) FROM jobs GROUP BY state").fetchall())


def _worker(path, identity, topology, lease_seconds, stop, crash_once):
    queue = Queue(path)
    try:
        while not stop.is_set():
            try:
                queue.heartbeat(identity)
                job = queue.claim(identity, lease_seconds) if topology == "peer_pull" else queue.assigned(identity)
                if job:
                    if crash_once:
                        os._exit(77)  # kill this disposable worker after it holds a lease
                    time.sleep(job["duration"])
                    queue.complete(job)
                else:
                    stop.wait(.003)
            except sqlite3.OperationalError:
                stop.wait(.005)
    finally:
        pass


def _dispatcher(path, identity, lease_seconds, stop, crash_once):
    queue = Queue(path)
    while not stop.is_set():
        try:
            for worker in queue.idle():
                job = queue.claim(worker, lease_seconds, dispatcher=identity)
                if job and crash_once:
                    os._exit(71)
            stop.wait(.003)
        except sqlite3.OperationalError:
            stop.wait(.005)


def workload(regime, seed, count):
    rng = random.Random(seed)
    jobs = []
    for index in range(count):
        if regime == "serial":
            parents = [index - 1] if index else []
        elif regime == "layered":
            parents = list(range(max(0, (index // 4 - 1) * 4), index // 4 * 4)) if index >= 4 else []
        else:
            parents = []
        duration = .0005 if regime == "tiny" else rng.uniform(.008, .018)
        if regime == "skewed" and index % 5 == 0:
            duration *= 5
        jobs.append({"id": index, "parents": parents, "duration": duration})
    return jobs


def execute_cell(path, row, workers=3, count=24, timeout=25):
    jobs = workload(row["regime"], row["seed"], count)
    queue = Queue(path)
    queue.initialize(jobs, workers)
    context = mp.get_context("spawn")
    stop = context.Event()
    lease_seconds = max(job["duration"] for job in jobs) + .25
    processes, recoveries, component_events = {}, [], []
    started = time.monotonic()
    cpu_before = resource.getrusage(resource.RUSAGE_CHILDREN)
    for index in range(workers):
        identity = f"peer-{index}"
        p = context.Process(target=_worker, args=(str(path), identity, row["topology"], lease_seconds,
            stop, row["fault"] == "worker_crash" and index == 0))
        p.start()
        processes[identity] = p
    if row["topology"] == "centralized_ha":
        for index in range(2):
            identity = f"dispatcher-{index}"
            p = context.Process(target=_dispatcher, args=(str(path), identity, lease_seconds,
                stop, row["fault"] == "dispatcher_crash" and index == 0))
            p.start()
            processes[identity] = p
    timed_out = False
    try:
        while True:
            counts = queue.counts()
            if counts.get("done", 0) == count:
                break
            if time.monotonic() - started > timeout:
                timed_out = True
                break
            for identity, process in list(processes.items()):
                if process.exitcode in (77, 71):
                    detected = time.monotonic()
                    process.join()
                    target = _worker if identity.startswith("peer") else _dispatcher
                    args = ((str(path), identity, row["topology"], lease_seconds, stop, False)
                            if target is _worker else (str(path), identity, lease_seconds, stop, False))
                    replacement = context.Process(target=target, args=args)
                    replacement.start()
                    recoveries.append({"component": identity, "exitcode": process.exitcode,
                                       "detected_seconds": detected - started,
                                       "restart_seconds": time.monotonic() - detected})
                    processes[identity] = replacement
            if row["fault"] == "db_contention" and not component_events:
                with queue.db() as db:
                    db.execute("BEGIN IMMEDIATE")
                    start_lock = time.monotonic()
                    time.sleep(.08)
                    component_events.append({"kind": "database_write_lock", "seconds": time.monotonic() - start_lock})
            stop.wait(.005)
    finally:
        elapsed = time.monotonic() - started
        stop.set()
        for process in processes.values():
            process.join(timeout=2)
            if process.is_alive():
                process.terminate()
                process.join()
    with queue.db() as db:
        events = [dict(r) for r in db.execute("SELECT * FROM events ORDER BY seq")]
        final_jobs = [dict(r) for r in db.execute("SELECT * FROM jobs ORDER BY id")]
        effects = [dict(r) for r in db.execute("SELECT * FROM effects ORDER BY job")]
    expected = {job["id"]: digest({"job": job["id"]}) for job in jobs}
    invalid = sum(e["body"] != expected[e["job"]] for e in effects)
    cpu_after = resource.getrusage(resource.RUSAGE_CHILDREN)
    return {**row, "benchmark": "synthetic_timed_process_runtime", "jobs": jobs,
        "evaluation": {"success": len(effects) == count and invalid == 0 and not timed_out,
                       "completed_jobs": len(effects), "expected_jobs": count, "invalid_effects": invalid,
                       "duplicate_effects": len(effects) - len({e["job"] for e in effects})},
        "wall_seconds_including_spawn": elapsed, "throughput": len(effects) / elapsed,
        "retried_jobs": sum(job["attempt"] > 1 for job in final_jobs),
        "attempts": sum(job["attempt"] for job in final_jobs),
        "database_bytes": Path(path).stat().st_size, "events": events, "final_jobs": final_jobs,
        "effects": effects, "recoveries": recoveries, "component_events": component_events,
        "timed_out": timed_out, "failure_domain": "processes on one Colab VM",
        "child_cpu_user_seconds": cpu_after.ru_utime - cpu_before.ru_utime,
        "child_cpu_system_seconds": cpu_after.ru_stime - cpu_before.ru_stime,
        "child_rss_cumulative_highwater_kib": cpu_after.ru_maxrss,
        "fault_observed": (bool(recoveries) if row["fault"] == "worker_crash" else
            any(r["component"].startswith("dispatcher") for r in recoveries) if row["fault"] == "dispatcher_crash" and row["topology"] == "centralized_ha" else
            None if row["fault"] == "dispatcher_crash" else bool(component_events) if row["fault"] == "db_contention" else False),
        "dispatch_fault_applicable": row["topology"] == "centralized_ha",
        "ledger": {"model_calls": 0, "model_tokens": 0, "reason": "no model used"}}


def run_process_smoke(root, output, config_path):
    require_colab()
    root, output = Path(root), Path(output)
    output.mkdir(parents=True, exist_ok=True)
    config = json.loads(Path(config_path).read_text())
    rows = []
    for seed in config["seeds"]:
        for regime in config["regimes"]:
            for fault in config["faults"]:
                for topology in ("peer_pull", "centralized_ha"):
                    row = dict(seed=seed, regime=regime, fault=fault, topology=topology)
                    rows.append({**row, "run_id": digest(row)[:20]})
    random.Random(config["schedule_seed"]).shuffle(rows)
    manifest = {"config": config, "schedule": rows, "sources": source_manifest(root),
                "platform": platform_record(), "stage": "readiness_smoke"}
    manifest["hash"] = digest(manifest)
    manifest_path = output / "manifest.json"
    if manifest_path.exists():
        raise FileExistsError("Use a new process campaign directory; retain every attempt")
    atomic_json(manifest_path, manifest)
    for row in rows:
        path = output / f"{row['run_id']}.sqlite"
        try:
            result = execute_cell(path, row, workers=config["workers"], count=config["jobs"])
        except Exception as exc:
            result = {**row, "error": {"type": type(exc).__name__, "message": str(exc)},
                      "evaluation": {"success": False}}
        result["manifest_hash"] = manifest["hash"]
        atomic_json(output / "results" / f"{row['run_id']}.json", result)
        print(json.dumps({"process_run": row["run_id"], "success": result["evaluation"]["success"]}), flush=True)
    values = [json.loads(p.read_text()) for p in (output / "results").glob("*.json")]
    groups = []
    for topology in ("peer_pull", "centralized_ha"):
        selected = [r for r in values if r["topology"] == topology]
        groups.append({"topology": topology, "runs": len(selected),
            "successes": sum(r["evaluation"]["success"] for r in selected),
            "median_wall_seconds": statistics.median(r["wall_seconds_including_spawn"] for r in selected if "wall_seconds_including_spawn" in r)
                if any("wall_seconds_including_spawn" in r for r in selected) else None})
    report = {"scheduled": len(rows), "finished": len(values), "groups": groups,
              "claim": "readiness only; timed jobs and one VM, not LLM reasoning or physical fault tolerance"}
    atomic_json(output / "report.json", report)
    return report
