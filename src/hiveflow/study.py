import importlib.metadata
import json
import os
import random
import subprocess
import time
import traceback
from contextlib import contextmanager
from pathlib import Path
from .common import atomic_json, digest, platform_record, require_colab, source_manifest
from .graph import Graph
from .model import TransformersModel
from .runtime import episode
from .scheduler import CentralizedHA, PeerPull
from .tasks import Diagnostic


def validate_config(config):
    if config.get('stage') not in {'smoke', 'development', 'confirmation'}:
        raise ValueError('Unknown experiment stage')
    if config.get('benchmark') not in {'diagnostic', 'appworld'}:
        raise ValueError('No validated adapter for the requested benchmark')
    for key in ('seeds', 'families', 'conditions', 'methods', 'topologies'):
        values = config.get(key, [])
        if not values or len(set(values)) != len(values):
            raise ValueError('Empty or duplicate schedule values: ' + key)
    if set(config['topologies']) - {'peer_pull', 'centralized_ha'}:
        raise ValueError('Unknown topology')
    if set(config['methods']) - {'single_agent','no_message','blind_share','public_gate','self_check','self_refine','rice','rice_budgeted','rice_unbound',
                                 'cmt','cmt_random','cmt_full_scan','cmt_self_pair','single_refute'}:
        raise ValueError('Unknown method')
    if config.get('memory_policy','shared_history') not in {'shared_history','peer_local'}:
        raise ValueError('Unknown memory policy')
    memories = config.get('memory_policies',[config.get('memory_policy','shared_history')])
    if not isinstance(memories,list) or not memories or any(m not in {'shared_history','peer_local'} for m in memories) or len(set(memories))!=len(memories):
        raise ValueError('Invalid memory policy schedule')
    if 'memory_policy' in config and 'memory_policies' in config:
        raise ValueError('Choose memory_policy or memory_policies, not both')
    if config.get('message_source','observed_history') not in {'observed_history','authored_donor'}:
        raise ValueError('Unknown message source')
    if 'max_tool_calls' in config['budget'] and (type(config['budget']['max_tool_calls']) is not int or config['budget']['max_tool_calls']<1):
        raise ValueError('Invalid tool budget')
    if any(type(config.get('contrast',{}).get(k,default)) is not int or config.get('contrast',{}).get(k,default)<1
           for k,default in [('max_probes',3),('max_probe_api_calls',48)]):
        raise ValueError('Invalid contrast budget')
    if any(type(config['budget'].get(key)) is not int or config['budget'][key] <= 0
           for key in ('max_steps','max_calls','max_tokens')):
        raise ValueError('Budgets must be positive integers')
    if config['benchmark'] == 'diagnostic' and set(config['families']) - {'inventory','booking','expenses'}:
        raise ValueError('Unknown diagnostic family')
    validated_preflight = None
    if config['benchmark'] == 'appworld':
        path = config.get('appworld_preflight_path')
        if not path or not Path(path).is_file():
            raise ValueError('Run and save the AppWorld compatibility preflight before model loading')
        preflight = json.loads(Path(path).read_text())
        if preflight.get('hash') != digest({k:v for k,v in preflight.items() if k != 'hash'}):
            raise ValueError('AppWorld preflight hash mismatch')
        if preflight.get('snapshot_replay') != 'passed' or preflight.get('adapter') != 'AppWorld':
            raise ValueError('AppWorld compatibility preflight did not pass')
        import hashlib
        adapter_hash = hashlib.sha256(Path(__file__).with_name('appworld.py').read_bytes()).hexdigest()
        if preflight.get('adapter_sha256') != adapter_hash:
            raise ValueError('AppWorld adapter changed after compatibility preflight')
        if config.get('external_preflight_hash', preflight['hash']) != preflight['hash']:
            raise ValueError('AppWorld preflight differs from the frozen campaign')
        validated_preflight = preflight.get('hash')
    if set(config['conditions']) - {'ordinary','stale','conflicting'}:
        raise ValueError('Unsupported task condition')
    if set(config['conditions']) != {'ordinary'} and (
            config['benchmark']=='appworld' or config.get('message_source','observed_history')!='authored_donor'):
        raise ValueError('Stale/conflicting conditions currently require the authored diagnostic donor; no natural perturbation is implemented')
    for policy in config.get('public_check_policies', []):
        if policy.get('mode') not in {'identity','noise','timeout','uninformative'} or not 0 <= policy.get('rate', -1) <= 1:
            raise ValueError('Invalid public check policy')
    if config['stage'] == 'confirmation':
        if not config.get('preregistration') or not validated_preflight or config['benchmark'] == 'diagnostic':
            raise ValueError('Confirmation requires external preflight and preregistered task IDs/endpoints')


def freeze(root, config_path, destination):
    root, destination = Path(root), Path(destination)
    if destination.exists():
        raise FileExistsError("Never overwrite a frozen schedule")
    config = json.loads(Path(config_path).read_text(encoding="utf-8"))
    validate_config(config)
    if config['benchmark'] == 'appworld':
        preflight = json.loads(Path(config['appworld_preflight_path']).read_text())
        config['external_preflight_hash'] = preflight['hash']
    from huggingface_hub import model_info
    config["model"]["revision"] = model_info(config["model"]["id"], revision=config["model"].get("revision", "main")).sha
    schedule = []
    for seed in config["seeds"]:
        for family in config["families"]:
            for condition in config["conditions"]:
                for method in config["methods"]:
                    for topology in config["topologies"]:
                        for check in config.get("public_check_policies", [{"mode": "identity", "rate": 0}]):
                            for memory in config.get('memory_policies',[config.get('memory_policy','shared_history')]):
                                row = dict(seed=seed, family=family, condition=condition,
                                           method=method, topology=topology, public_check_policy=check,memory_policy=memory)
                                schedule.append({**row, "run_id": digest(row)[:20]})
    random.Random(config["schedule_seed"]).shuffle(schedule)
    manifest = {"schema": 1, "created_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "config": config, "schedule": schedule, "sources": source_manifest(root),
                "study_type": "development" if config["stage"] == "smoke" else config["stage"]}
    manifest["freeze_hash"] = digest(manifest)
    atomic_json(destination, manifest)
    return {"runs": len(schedule), "freeze_hash": manifest["freeze_hash"]}


def verify_freeze(manifest):
    body = {k: v for k, v in manifest.items() if k != "freeze_hash"}
    if digest(body) != manifest["freeze_hash"]:
        raise ValueError("Schedule/config freeze hash mismatch")


@contextmanager
def campaign_lock(output):
    import fcntl  # Colab Linux, not the developer Windows host
    output = Path(output)
    output.mkdir(parents=True, exist_ok=True)
    with (output / ".campaign.lock").open("a+") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise RuntimeError("Campaign is live in another process; do not restart it") from exc
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def run(root, frozen_path, output, limit=None):
    require_colab()
    with campaign_lock(output):
        return _run(root, frozen_path, output, limit)


def _run(root, frozen_path, output, limit=None):
    root, output = Path(root), Path(output)
    manifest = json.loads(Path(frozen_path).read_text())
    verify_freeze(manifest)
    validate_config(manifest['config'])
    if source_manifest(root) != manifest["sources"]:
        raise RuntimeError("Source changed after schedule freeze")
    output.mkdir(parents=True, exist_ok=True)
    if (output / "manifest.json").exists():
        if json.loads((output / "manifest.json").read_text())["freeze_hash"] != manifest["freeze_hash"]:
            raise RuntimeError("Output directory belongs to a different campaign")
    else:
        atomic_json(output / "manifest.json", manifest)
    load_start = time.perf_counter()
    model = TransformersModel(manifest["config"]["model"])
    metadata = {**platform_record(), **model.metadata(), "model_load_seconds": time.perf_counter() - load_start, "pip": sorted(
        f"{d.metadata['Name']}=={d.version}" for d in importlib.metadata.distributions() if d.metadata["Name"])}
    session_id = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()) + f"-{os.getpid()}"
    atomic_json(output / "sessions" / f"{session_id}.json", metadata)
    completed = 0
    for row in manifest["schedule"]:
        result_path = output / "results" / f"{row['run_id']}.json"
        if result_path.exists():
            continue
        active = output / "active" / f"{row['run_id']}.json"
        if active.exists():
            # A disconnected/crashed run stays a failure. No invisible replacement by a lucky retry.
            previous = json.loads(active.read_text())
            result = {**row, "session": session_id, "error": {"type": "InterruptedRun"},
                      "evaluation": {"success": False},
                      "ledger": {**previous.get("ledger", {}), "cost_incomplete": True},
                      "previous_attempt": previous}
        else:
            atomic_json(active, {**row, "session": session_id, "status": "started"})
            try:
                if manifest["config"].get("benchmark", "diagnostic") == "appworld":
                    from .appworld import AppWorldEnvironment
                    env = AppWorldEnvironment(row["family"], row["seed"])
                else:
                    env = Diagnostic(row["family"], row["seed"], row["condition"])
                graph = Graph(output / "active" / f"{row['run_id']}.sqlite")
                scheduler = PeerPull() if row["topology"] == "peer_pull" else CentralizedHA()
                from .experiments import PublicCheckPerturbation
                perturbation = PublicCheckPerturbation(row["seed"], **row["public_check_policy"])
                result = {**episode(model, env, row["method"], row["seed"], graph,
                    scheduler=scheduler, progress=lambda event: atomic_json(active, {**row, "session": session_id, **event}),
                    preview_policy=perturbation,
                    memory_policy=row.get('memory_policy',manifest['config'].get('memory_policy','shared_history')),
                    message_source=manifest['config'].get('message_source','observed_history'),
                    contrast_options=manifest['config'].get('contrast',{}),
                    **manifest["config"]["budget"]), **row, "session": session_id}
                result["public_check_interventions"] = perturbation.events
            except Exception as exc:
                result = {**row, "session": session_id, "evaluation": {"success": False},
                    "error": {"type": type(exc).__name__, "message": str(exc), "traceback": traceback.format_exc()},
                    "ledger": {**json.loads(active.read_text()).get("ledger", {}), "cost_incomplete": True},
                    "partial": json.loads(active.read_text())}
        result["freeze_hash"] = manifest["freeze_hash"]
        atomic_json(result_path, result)
        completed += 1
        print(json.dumps({"run": row["run_id"], "success": result["evaluation"]["success"],
                          "error": result.get("error"), "done_this_session": completed}), flush=True)
        if limit is not None and completed >= limit:
            break
    return audit(output)


def audit(output):
    output = Path(output)
    manifest = json.loads((output / "manifest.json").read_text())
    verify_freeze(manifest)
    scheduled = {r["run_id"]: r for r in manifest["schedule"]}
    results = [json.loads(p.read_text()) for p in sorted((output / "results").glob("*.json"))]
    if len({r["run_id"] for r in results}) != len(results):
        raise ValueError("Duplicate run IDs")
    for result in results:
        if result["run_id"] not in scheduled or result["freeze_hash"] != manifest["freeze_hash"]:
            raise ValueError("Unscheduled/mismatched result")
        if any(result.get(k) != v for k, v in scheduled[result["run_id"]].items()):
            raise ValueError("Run metadata differs from schedule")
    report = {"scheduled": len(scheduled), "finished": len(results),
              "successes": sum(r["evaluation"]["success"] for r in results),
              "errors": sum(bool(r.get("error")) for r in results),
              "pending": len(scheduled) - len(results), "complete": len(scheduled) == len(results)}
    atomic_json(output / "audit.json", report)
    return report
