import time
from datetime import datetime, timezone
from dataclasses import asdict
from .common import canonical
from .protocol import Ledger, decide


class Peer:
    """Identical peer code and permissions; donor/recipient functions rotate every step."""
    def __init__(self, identity):
        self.identity = identity

    def message(self, model, env, history, seed, ledger):
        return ledger.call(model,
            "You are an equal-rank peer. Read the supplied task and available observations. "
            "Return a short JSON claim with observation (string) and suggested_action (one allowed action object). "
            "Use observed values; do not copy the contract or claim independent verification. "
            + canonical({"view": env.donor_view(), "history": history}) + "\nCLAIM JSON:\n",
            seed, f"message:{self.identity}")


def episode(model, env, method, seed, graph, max_steps=4, max_calls=20, max_tokens=60000,
            scheduler=None, progress=None, preview_policy=None):
    from .scheduler import PeerPull
    scheduler = scheduler or PeerPull()
    peers = [Peer(f"peer-{i}") for i in range(1 if method == "single_agent" else 3)]
    ledger = Ledger(max_calls, max_tokens, progress=progress)
    history, decisions = [], []
    root = f"goal-{seed}"
    graph.create(root, "goal", env.contract, "runtime")
    start = time.perf_counter()
    started_utc = datetime.now(timezone.utc).isoformat()
    error = None
    previews = 0
    try:
        for step in range(max_steps):
            if env.done:
                break
            donor = peers[(step + 1) % len(peers)]
            task = f"{root}:step-{step}"
            graph.create(task, "task", {"goal": root, "history": history}, "runtime")
            recipient, lease = scheduler.assign(graph, task, peers, step)
            checkpoint = env.snapshot()
            # Preserve donor work in every arm so message ablation does not gain a free extra call.
            message = None if method == "single_agent" else donor.message(model, env, history, seed + step, ledger)
            graph.create(task + ":claim", "claim", {"text": message, "state": checkpoint}, donor.identity)
            decision = decide(model, env, history, message, method, seed + step, ledger,
                              recipient.identity, preview_policy=preview_policy)
            previews += len(decision.branches)
            if decision.lease and not decision.lease.valid(message, recipient.identity, env.snapshot(), env.contract):
                raise RuntimeError("evidence_lease_invalidated")
            # A single-host scheduler serializes model execution. External transactional effects are out of scope.
            receipt = env.step(decision.action, checkpoint)
            graph.create(task + ":evidence", "evidence", {"receipt": receipt, "state": checkpoint}, recipient.identity)
            graph.commit(lease, {"decision": asdict(decision), "receipt": receipt})
            history.append({"action": decision.action, "observation": receipt})
            decisions.append({**asdict(decision), "checkpoint": checkpoint, "message": message,
                              "recipient": recipient.identity, "history_before": history[:-1]})
    except Exception as exc:
        error = {"type": type(exc).__name__, "message": str(exc)}
    # Keep failures in the denominator. A successful early action followed by error is still a run error.
    evaluation = env.evaluate()
    if error:
        evaluation["success"] = False
    return {"seed": seed, "method": method, "error": error, "evaluation": evaluation,
            "started_utc": started_utc, "finished_utc": datetime.now(timezone.utc).isoformat(),
            "wall_seconds": time.perf_counter() - start, "ledger": ledger.summary(),
            "calls": ledger.calls, "call_attempts": ledger.attempts, "decisions": decisions, "history": history,
            "public_preview_calls": previews, "live_tool_calls": len(history), "audit": graph.audit(),
            "invalid_live_actions": sum(h["action"].get("op") == "invalid" for h in history),
            "rejected_live_actions": sum(h["observation"].get("valid") is False for h in history),
            "inconclusive_decisions": sum(d["status"] == "inconclusive" for d in decisions),
            "topology": scheduler.name, "failure_domain": "single Colab VM",
            "serial_inference": True}
