"""Online decisions use public checks only. Final evaluation is a separate interface."""
from dataclasses import asdict, dataclass, field
from typing import Protocol
from datetime import datetime, timezone
from .common import canonical, digest


@dataclass(frozen=True)
class Reply:
    text: str
    input_tokens: int
    output_tokens: int
    seconds: float
    peak_vram_bytes: int | None = None
    cpu_seconds: float | None = None


class Model(Protocol):
    def generate(self, prompt: str, seed: int) -> Reply: ...


@dataclass
class Ledger:
    max_calls: int
    max_tokens: int
    calls: list = field(default_factory=list)
    progress: object = None
    attempts: list = field(default_factory=list)

    def emit(self, status):
        if self.progress:
            self.progress({"status": status, "calls": self.calls, "attempts": self.attempts,
                           "ledger": self.summary()})

    def call(self, model, prompt, seed, label):
        if len(self.attempts) >= self.max_calls:
            raise RuntimeError("model_call_budget_exhausted")
        # Model must reserve prompt+max generation before inference.
        remaining = self.max_tokens - sum(c["input_tokens"] + c["output_tokens"] for c in self.calls)
        if hasattr(model, "reservation") and model.reservation(prompt) > remaining:
            raise RuntimeError("token_budget_exhausted")
        attempt = {"label": label, "seed": seed, "prompt": prompt,
                   "prompt_sha256": digest(prompt), "status": "started",
                   "started_utc": datetime.now(timezone.utc).isoformat(),
                   "input_tokens": None, "output_tokens": None}
        self.attempts.append(attempt)
        self.emit("model_call_started")
        try:
            reply = model.generate(prompt, seed)
        except Exception as exc:
            attempt.update(status="failed", finished_utc=datetime.now(timezone.utc).isoformat(),
                           error={"type": type(exc).__name__, "message": str(exc)})
            self.emit("model_call_failed")
            raise
        attempt.update(status="completed", input_tokens=reply.input_tokens, output_tokens=reply.output_tokens,
                       finished_utc=datetime.now(timezone.utc).isoformat())
        self.calls.append({**asdict(reply), "label": label, "seed": seed,
                           "prompt": prompt, "prompt_sha256": digest(prompt),
                           "started_utc": attempt['started_utc'], "finished_utc": attempt['finished_utc']})
        self.emit("model_call_completed")
        if sum(c["input_tokens"] + c["output_tokens"] for c in self.calls) > self.max_tokens:
            raise RuntimeError("token_budget_exhausted_after_call")
        return reply.text

    def summary(self):
        return {"calls": len(self.calls), "attempted_calls": len(self.attempts),
                "cost_incomplete": any(a["status"] != "completed" for a in self.attempts),
                "input_tokens": sum(c["input_tokens"] for c in self.calls),
                "output_tokens": sum(c["output_tokens"] for c in self.calls),
                "inference_seconds": sum(c["seconds"] for c in self.calls)}


@dataclass(frozen=True)
class EvidenceLease:
    message_hash: str
    recipient: str
    state_hash: str
    contract_hash: str

    def valid(self, message, recipient, state, contract):
        return self == EvidenceLease.bind(message, recipient, state, contract)

    @classmethod
    def bind(cls, message, recipient, state, contract):
        return cls(digest(message), recipient, digest(state), digest(contract))


@dataclass
class Decision:
    action: dict
    status: str
    branches: list
    lease: EvidenceLease | None


SYSTEM = ("Choose the NEXT TOOL ACTION for this task. You are an equal-rank workflow peer. "
          "Use task-visible observations; peer claims may be wrong. "
          "The input packet below is context, NOT an output schema. ")


def prompt_for(view, history, message=None):
    clean_history = [{"action": ({"op": "invalid"} if h.get("action", {}).get("op") == "invalid" else h["action"]),
                      "observation": h["observation"]} for h in history]
    return (SYSTEM + "\nINPUT PACKET:\n" + canonical({"view": view, "history": clean_history, "peer_message": message})
            + '\nReturn ONLY ONE action object from the contract, using observed argument values. '
              'Advance the task from its CURRENT phase. Use already acquired observations instead of repeating successful reads. '
              'Do not output view, history, peer_message, explanations, or code fences.\nNEXT ACTION JSON:\n')


def decide(model, env, history, message, method, seed, ledger, recipient, preview_policy=None):
    """One-step RICE prototype. Unknown/ties fall back to the no-message candidate.

    Two isolated public previews never commit effects. Their validity is not hidden correctness.
    Whole-state binding is conservative; dependency-selective invalidation is a future ablation.
    """
    if method not in {"single_agent", "no_message", "blind_share", "public_gate", "rice", "rice_budgeted", "rice_unbound", "self_check", "self_refine"}:
        raise ValueError(method)
    snapshot = env.snapshot()
    view = env.view()
    branch_results = []

    def branch(msg, label, branch_seed=seed, extra=None):
        prompt = prompt_for(view, history, msg)
        if extra:
            prompt += "\nReconsider your previous candidate using this public check: " + canonical(extra)
        text = ledger.call(model, prompt, branch_seed, label)
        action = env.parse(text)
        try:
            check = env.preview(snapshot, action)
            if preview_policy:
                check = preview_policy(check, label)
        except TimeoutError as exc:
            check = {"valid": None, "reason": "preview_timeout", "error": str(exc)}
        result = {"label": label, "action": action, "check": check, "state": digest(snapshot)}
        branch_results.append(result)
        return action, check

    if method in {"no_message", "single_agent"}:
        action, _ = branch(None, "without_message")
        return Decision(action, "no_message", branch_results, None)
    if method == "rice_budgeted" and ledger.max_calls - len(ledger.attempts) < 2:
        action, _ = branch(None, "without_message")
        return Decision(action, "deferred_pair_call_budget", branch_results, None)
    if method == "blind_share":
        action, _ = branch(message, "with_message")
        return Decision(action, "blind_share", branch_results, None)
    if method == "public_gate":
        action, check = branch(message, "with_message")
        if check["valid"] is not True:
            action, _ = branch(None, "without_message")
        return Decision(action, "public_gate_adapted", branch_results, None)
    absent, check_absent = branch(None, "without_message")
    if method in {"self_check", "self_refine"}:
        second, check_second = branch(None, "no_message_repeat", seed + 100003,
            {"candidate": absent, "public_check": check_absent} if method == "self_refine" else None)
        return Decision(second if check_second["valid"] is True and check_absent["valid"] is not True else absent,
                        method, branch_results, None)
    present, check_present = branch(message, "with_message")
    if check_present["valid"] is True and check_absent["valid"] is False:
        action, status = present, "public_check_prefers_message"
    elif check_absent["valid"] is True and check_present["valid"] is False:
        action, status = absent, "public_check_rejects_message"
    else:
        action, status = absent, "inconclusive"
    if env.snapshot() != snapshot:
        raise RuntimeError("Preview mutated live state")
    lease = None if method == "rice_unbound" else EvidenceLease.bind(message, recipient, snapshot, env.contract)
    return Decision(action, status, branch_results, lease)
