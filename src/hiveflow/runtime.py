import time
import copy
from datetime import datetime, timezone
from dataclasses import asdict
from .common import canonical, digest
from .protocol import Ledger, decide, compact_history


class Peer:
    """Identical peer code and permissions; donor/recipient functions rotate every step."""
    def __init__(self, identity):
        self.identity = identity
        self.history = []

    def message(self, model, env, history, seed, ledger, source='observed_history'):
        view = env.donor_view() if source=='authored_donor' else env.view()
        return ledger.call(model,
            "You are an equal-rank peer. Read the supplied task and available observations. "
            "Return a short JSON claim with observation (string) and suggested_action (one allowed action object). "
            "Use observed values; do not copy the contract or claim independent verification. "
            + canonical({"view": view, "history": compact_history(history)}) + "\nCLAIM JSON:\n",
            seed, f"message:{self.identity}")


def episode(model, env, method, seed, graph, max_steps=4, max_calls=20, max_tokens=60000,
            scheduler=None, progress=None, preview_policy=None, memory_policy='shared_history',
            message_source='observed_history', contrast_options=None, max_tool_calls=10000):
    from .scheduler import PeerPull
    scheduler = scheduler or PeerPull()
    if memory_policy not in {'shared_history','peer_local'}: raise ValueError(memory_policy)
    if message_source not in {'observed_history','authored_donor'}: raise ValueError(message_source)
    peers = [Peer(f"peer-{i}") for i in range(1 if method == "single_agent" else 3)]
    ledger = Ledger(max_calls, max_tokens)
    env.tools.max_online_calls = max_tool_calls
    def report(event):
        if progress:
            progress({'calls':ledger.calls,'attempts':ledger.attempts,'ledger':ledger.summary(),
                      'protocol_events':ledger.protocol_events,
                      'tool_calls':env.tools.attempts,'tool_ledger':env.tools.summary(),**event})
    ledger.progress = report
    env.tools.progress = report
    history, shared_context, decisions = [], [], []
    previous_recipient = None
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
            donor = previous_recipient or peers[1 % len(peers)]
            task = f"{root}:step-{step}"
            graph.create(task, "task", {"goal": root, "completed_steps":len(history)}, "runtime")
            recipient, lease = scheduler.assign(graph, task, peers, step)
            checkpoint = env.snapshot()
            recipient_context = copy.deepcopy(shared_context if memory_policy=='shared_history' else recipient.history)
            donor_context = copy.deepcopy(shared_context if memory_policy=='shared_history' else donor.history)
            # Preserve donor work in every arm so message ablation does not gain a free extra call.
            message = None if method == "single_agent" else donor.message(model, env, donor_context,seed+step,ledger,message_source)
            graph.create(task + ":claim", "claim", {"text": message,"state_hash":digest(checkpoint),
                         'source_peer':donor.identity,'source_history_hash':digest(donor_context)},donor.identity)
            decision = decide(model, env, recipient_context, message, method, seed + step, ledger,
                              recipient.identity, preview_policy=preview_policy,contrast_options=contrast_options)
            previews += len(decision.branches)
            if decision.lease and not decision.lease.valid(message, recipient.identity, env.snapshot(), env.contract):
                raise RuntimeError("evidence_lease_invalidated")
            # A single-host scheduler serializes model execution. External transactional effects are out of scope.
            receipt = env.step(decision.action, checkpoint)
            graph.create(task + ":evidence", "evidence", {"receipt_hash":digest(receipt),"state_hash":digest(checkpoint)}, recipient.identity)
            graph.commit(lease, {"decision_hash":digest(asdict(decision)),"receipt_hash":digest(receipt)})
            probe_observations = [{'action':p['action'],'observation':{
                'valid':True,'data':p['result']['data'],'isolated_probe':True}}
                for p in decision.evidence.get('probes',[]) if p.get('result',{}).get('data_available') is True
                and p.get('result',{}).get('valid') is True]
            observation = {"action": decision.action, "observation": receipt}
            recipient.history.extend(copy.deepcopy(probe_observations+[observation]))
            shared_context.extend(copy.deepcopy(probe_observations+[observation]))
            history.append(observation)
            decisions.append({**asdict(decision), "checkpoint": checkpoint, "message": message,
                              "recipient": recipient.identity, "history_before":recipient_context,
                              'donor':donor.identity,'donor_history_before':copy.deepcopy(donor_context),
                              'memory_policy':memory_policy,'message_source':message_source})
            previous_recipient = recipient
    except Exception as exc:
        error = {"type": type(exc).__name__, "message": str(exc)}
    # Keep failures in the denominator. A successful early action followed by error is still a run error.
    policy_finished = time.perf_counter()
    evaluation = env.evaluate()
    evaluation_finished = time.perf_counter()
    if error:
        evaluation["success"] = False
    return {"seed": seed, "method": method, "error": error, "evaluation": evaluation,
            "started_utc": started_utc, "finished_utc": datetime.now(timezone.utc).isoformat(),
            "wall_seconds": time.perf_counter() - start, "ledger": ledger.summary(),
            'online_policy_seconds':policy_finished-start,
            'offline_evaluation_seconds':evaluation_finished-policy_finished,
            "calls": ledger.calls, "call_attempts": ledger.attempts, "decisions": decisions, "history": history,
            'protocol_events':ledger.protocol_events,'tool_calls':env.tools.attempts,
            'tool_ledger':env.tools.summary(),'memory_policy':memory_policy,'message_source':message_source,
            'peer_memories':{p.identity:p.history for p in peers},
            "public_preview_calls": previews, "live_tool_calls": len(history), "audit": graph.audit(),
            "invalid_live_actions": sum(h["action"].get("op") == "invalid" for h in history),
            "rejected_live_actions": sum(h["observation"].get("valid") is False for h in history),
            "inconclusive_decisions": sum(d["status"] == "inconclusive" for d in decisions),
            "topology": scheduler.name, "failure_domain": "single Colab VM",
            "serial_inference": True}
