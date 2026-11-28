import pytest
from hiveflow.experiments import Premise, PublicCheckPerturbation, paired_handoff, revalidate
from hiveflow.model import ScriptedModel
from hiveflow.protocol import Ledger
from hiveflow.tasks import Diagnostic
from hiveflow.process_lab import Queue, workload


def test_failed_model_calls_remain_in_budget_and_raw_record():
    model = ScriptedModel([])
    ledger = Ledger(1, 10000)
    with pytest.raises(StopIteration):
        ledger.call(model, "prompt", 1, "attempt")
    assert ledger.summary()["attempted_calls"] == 1
    assert ledger.summary()["cost_incomplete"]
    assert ledger.attempts[0]["input_tokens"] is None
    assert ledger.attempts[0]['finished_utc'] >= ledger.attempts[0]['started_utc']
    with pytest.raises(RuntimeError, match="call_budget"):
        ledger.call(model, "prompt", 1, "retry")


def test_dependency_omission_is_not_silently_safe():
    premises = [Premise("limit", "ge", 80)]
    initial, changed = {"limit": 100}, {"limit": 50}
    assert not revalidate(premises, initial, changed, "full_scan")["allow"]
    assert revalidate(premises, initial, changed, "dependency", declared_dependencies=[])["allow"]


def test_semantic_revalidation_keeps_still_valid_change():
    premises = [Premise("limit", "ge", 80)]
    before, after = {"limit": 100}, {"limit": 90}
    assert revalidate(premises, before, after, "dependency")["allow"]
    assert not revalidate(premises, before, after, "version_abort")["allow"]


def test_verifier_timeout_is_unknown_not_pass():
    policy = PublicCheckPerturbation(1, "timeout", 1)
    assert policy({"valid": True}, "branch")["valid"] is None
    assert policy.events[0]["original"]["valid"] is True


def test_paired_handoff_restores_same_state():
    env = Diagnostic("inventory", 5)
    env.step({"op": "inspect"}, env.snapshot())
    chosen = min((r for r in env.rows if r["available"]), key=lambda r: (r["cost"], r["id"]))
    action = {"op": "commit", "id": chosen["id"], "version": 0}
    capsule = {"checkpoint": env.snapshot(), "message": "candidate", "recipient": "peer-0", "history_before": []}
    result = paired_handoff(ScriptedModel([action, action]), lambda: Diagnostic("inventory", 5),
                            capsule, 10, {"max_steps": 1, "max_calls": 2, "max_tokens": 100000})
    assert len({r["checkpoint_hash"] for r in result["results"]}) == 1
    assert all(r["evaluation"]["success"] for r in result["results"])


def test_process_queue_effect_is_atomic_and_fenced(tmp_path):
    queue = Queue(tmp_path / "jobs.sqlite")
    queue.initialize(workload("parallel", 3, 1), 2)
    lease = queue.claim("peer-0", 10)
    assert queue.complete(lease)
    assert not queue.complete(lease)
    with queue.db() as db:
        assert db.execute("SELECT COUNT(*) FROM effects").fetchone()[0] == 1


def test_process_queue_respects_dependencies(tmp_path):
    queue = Queue(tmp_path / "jobs.sqlite")
    queue.initialize(workload("serial", 3, 2), 2)
    first = queue.claim("peer-0", 10)
    assert queue.claim("peer-1", 10) is None
    queue.complete(first)
    assert queue.claim("peer-1", 10)["id"] == 1
