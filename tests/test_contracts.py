import json
from concurrent.futures import ThreadPoolExecutor
import pytest
from hiveflow.graph import Graph, StaleRevision
from hiveflow.model import ScriptedModel
from hiveflow.protocol import EvidenceLease, Ledger, decide, prompt_for
from hiveflow.runtime import Peer, episode
from hiveflow.scheduler import CentralizedHA, PeerPull
from hiveflow.tasks import Diagnostic
from hiveflow.common import digest


def test_fencing_blocks_old_owner(tmp_path):
    graph = Graph(tmp_path / "graph.sqlite")
    graph.create("task", "task", {}, "p0")
    old = graph.claim("task", "p0", ttl=1, now=10)
    new = graph.claim("task", "p1", ttl=10, now=12)
    with pytest.raises(StaleRevision):
        graph.commit(old, {"unsafe": True}, now=12)
    graph.commit(new, {"safe": True}, now=13)
    assert graph.get("task")["payload"] == {"safe": True}


def test_only_one_equal_peer_can_claim(tmp_path):
    graph = Graph(tmp_path / "graph.sqlite")
    graph.create("task", "task", {}, "peer-0")
    with ThreadPoolExecutor(max_workers=8) as executor:
        leases = list(executor.map(lambda i: graph.claim("task", f"peer-{i}", now=100), range(8)))
    assert sum(lease is not None for lease in leases) == 1


def test_audit_detects_tampering(tmp_path):
    graph = Graph(tmp_path / "graph.sqlite")
    graph.create("task", "task", {}, "p")
    assert graph.audit()["events"] == 1
    with graph.connection() as db:
        db.execute("UPDATE events SET body='{}'")
    with pytest.raises(ValueError):
        graph.audit()


@pytest.mark.parametrize("field", ["message", "recipient", "state", "contract"])
def test_evidence_binding_cannot_cross_context(field):
    values = {"message": "claim", "recipient": "p", "state": {"v": 1}, "contract": "goal"}
    lease = EvidenceLease.bind(**values)
    values[field] = "changed"
    assert not lease.valid(**values)


def test_preview_is_read_only_and_hidden_answer_not_public():
    env = Diagnostic("inventory", 11)
    before = env.snapshot()
    for row in env.rows:
        env.preview(before, {"op": "commit", "id": row["id"], "version": row["version"]})
    assert env.snapshot() == before
    assert "reference_id" not in json.dumps(env.view())
    assert "reference_id" not in prompt_for(env.view(), [])


def test_public_validity_does_not_mean_correctness():
    env = Diagnostic("inventory", 11)
    env.rows[1].update(available=True, cost=100)
    env.step({"op": "inspect"}, env.snapshot())
    action = {"op": "commit", "id": env.rows[1]["id"], "version": 0}
    assert env.preview(env.snapshot(), action)["valid"]
    env.step(action, env.snapshot())
    assert not env.evaluate()["success"]


def test_counterfactual_rejects_publicly_invalid_message_action():
    env = Diagnostic("inventory", 11)
    model = ScriptedModel([{"op": "inspect"}, {"op": "commit", "id": "absent", "version": 0}])
    ledger = Ledger(2, 100000)
    decision = decide(model, env, [], "wrong claim", "rice", 5, ledger, "peer-0")
    assert decision.action == {"op": "inspect"}
    assert decision.status == "public_check_rejects_message"
    assert ledger.summary()["calls"] == 2
    assert ledger.summary()["input_tokens"] > 0


def test_ties_are_not_declared_message_benefits():
    env = Diagnostic("inventory", 11)
    model = ScriptedModel([{"op": "inspect"}, {"op": "inspect"}])
    decision = decide(model, env, [], "claim", "rice", 5, Ledger(2, 100000), "peer-0")
    assert decision.status == "inconclusive"


def test_budget_reserves_generation_before_call():
    model = ScriptedModel(["should not be used"])
    ledger = Ledger(1, 10)
    with pytest.raises(RuntimeError, match="token_budget"):
        ledger.call(model, "too long", 1, "check")
    assert ledger.calls == []


def test_stale_effect_is_rejected():
    env = Diagnostic("booking", 11)
    before = env.snapshot()
    env.rows[0]["version"] += 1
    result = env.step({"op": "commit", "id": env.rows[0]["id"], "version": 0}, before)
    assert result["reason"] == "stale_state"
    assert not env.done


def test_centralized_dispatcher_failover_uses_same_worker_contract(tmp_path):
    graph = Graph(tmp_path / "graph.sqlite")
    graph.create("task", "task", {}, "runtime")
    scheduler = CentralizedHA()
    scheduler.fail(0)
    peer, lease = scheduler.assign(graph, "task", [Peer("p0"), Peer("p1")], 0)
    assert scheduler.dispatch_log[-1]["dispatcher"] == 1
    graph.commit(lease, {"worker": peer.identity})
    assert graph.get("task")["status"] == "done"


@pytest.mark.parametrize("scheduler", [PeerPull(), CentralizedHA()])
def test_episode_retains_solver_failure(tmp_path, scheduler):
    model = ScriptedModel(["observation", "invalid JSON"])
    graph = Graph(tmp_path / "graph.sqlite")
    result = episode(model, Diagnostic("expenses", 11), "blind_share", 11, graph,
                     max_steps=2, max_tokens=100000, scheduler=scheduler)
    assert result["error"] is not None  # fixture runs out; preserve the failed attempt
    assert result["evaluation"]["success"] is False
    assert result["ledger"]["calls"] == 2


def test_schedule_hash_detects_edits():
    from hiveflow.study import verify_freeze
    frozen = {"schedule": [1], "config": {}}
    frozen["freeze_hash"] = digest(frozen)
    verify_freeze(frozen)
    frozen["schedule"].append(2)
    with pytest.raises(ValueError):
        verify_freeze(frozen)


def test_inspection_requirement_is_enforced_by_public_and_final_checks():
    env = Diagnostic("inventory", 11)
    row = env.rows[0]
    action = {"op": "commit", "id": row["id"], "version": 0}
    assert not env.preview(env.snapshot(), action)["valid"]
    assert not env.evaluate()["inspection_contract_satisfied"]
    env.step({"op": "inspect"}, env.snapshot())
    assert env.preview(env.snapshot(), action)["valid"]


def test_parser_accepts_only_one_complete_object():
    from hiveflow.parsing import action_object
    assert action_object('```json\n{"op":"inspect"}\n```') == {"op": "inspect"}
    assert action_object('Prefix {"op":"inspect"}')["op"] == "invalid"
    assert action_object('```json\n{"op":"inspect"}')["op"] == "invalid"
    assert action_object('{"op":"inspect","op":"commit"}')["op"] == "invalid"


def test_bad_schedule_is_rejected_before_model_download():
    from hiveflow.study import validate_config
    with pytest.raises(ValueError, match='stage'):
        validate_config({'stage': 'invented'})


def test_complete_workflow_requires_inspect_then_correct_commit(tmp_path):
    env = Diagnostic('inventory', 173)
    row = min((r for r in env.rows if r['available']), key=lambda r:(r['cost'],r['id']))
    model = ScriptedModel([{'op':'inspect'}, {'op':'commit','id':row['id'],'version':row['version']}])
    result = episode(model, env, 'single_agent', 173, Graph(tmp_path/'complete.sqlite'),
                     max_steps=3, max_calls=3, max_tokens=100000)
    assert result['error'] is None
    assert result['evaluation']['success']
    assert result['evaluation']['inspection_contract_satisfied']
    assert result['ledger']['calls'] == 2


@pytest.mark.parametrize('fault', ['tamper', 'adapter_changed', 'campaign_changed'])
def test_external_preflight_is_bound_before_model_loading(tmp_path, fault):
    import json, hashlib
    from pathlib import Path
    import hiveflow.appworld as adapter
    from hiveflow.study import validate_config
    config = json.loads((Path(__file__).parents[1]/'configs/smoke.json').read_text())
    config['benchmark'] = 'appworld'
    config['families'] = ['public-dev-task-id']
    record = {'adapter':'AppWorld','snapshot_replay':'passed',
              'adapter_sha256':hashlib.sha256(Path(adapter.__file__).read_bytes()).hexdigest()}
    if fault == 'adapter_changed': record['adapter_sha256'] = '0'*64
    record['hash'] = digest(record)
    if fault == 'tamper': record['task_id'] = 'modified-after-hash'
    if fault == 'campaign_changed': config['external_preflight_hash'] = '1'*64
    path = tmp_path/'preflight.json'
    path.write_text(json.dumps(record))
    config['appworld_preflight_path'] = str(path)
    with pytest.raises(ValueError, match='preflight|adapter'):
        validate_config(config)
