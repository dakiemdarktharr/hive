"""E05/E08/E10 experiment mechanisms. Public signals and final evaluation stay separate."""
import copy
import random
import time
from dataclasses import asdict, dataclass
from .common import digest
from .protocol import Ledger, decide


class PublicCheckPerturbation:
    def __init__(self, seed, mode="identity", rate=0):
        if mode not in {"identity", "noise", "timeout", "uninformative"}:
            raise ValueError(mode)
        if not 0 <= rate <= 1:
            raise ValueError("rate must be in [0,1]")
        self.rng, self.mode, self.rate = random.Random(seed), mode, rate
        self.events = []

    def __call__(self, check, label):
        observed = copy.deepcopy(check)
        triggered = self.rng.random() < self.rate
        if self.mode == "uninformative":
            observed = {"valid": None, "reason": "no_discriminating_public_check"}
        elif triggered and self.mode == "noise":
            observed["valid"] = not bool(check["valid"])
        elif triggered and self.mode == "timeout":
            observed = {"valid": None, "reason": "injected_verifier_timeout"}
        self.events.append({"label": label, "mode": self.mode, "injected": triggered,
                            "original": check, "observed": observed})
        return observed


def restore_environment(factory, capsule):
    env = factory()
    state = capsule["checkpoint"]
    if "rows" in state:
        env.rows = copy.deepcopy(state["rows"])
        env.done, env.selected, env.attempts = state["done"], state["selected"], state["attempts"]
        env.inspected = state["inspected"]
    elif "actions" in state:
        env.actions, env.outputs, env.done = copy.deepcopy(state["actions"]), copy.deepcopy(state["outputs"]), state["done"]
    else:
        raise ValueError("Adapter needs an explicit checkpoint restoration implementation")
    if digest(env.snapshot()) != digest(state):
        raise ValueError("Restored checkpoint differs from frozen recipient state")
    return env


def paired_handoff(model, factory, capsule, seed, budget, altered_message=None, progress=None):
    """Fixed first-message intervention followed by the same no-message rollout policy.

    Alteration must be supplied explicitly before this function; no hidden reference is used
    to create a convenient wrong message. Natural and altered conditions remain labelled.
    """
    variants = [("absent", None), ("original", capsule["message"])]
    if altered_message is not None:
        variants.append(("altered", altered_message))
    results = []
    for variant, message in variants:
        env = restore_environment(factory, capsule)
        env.tools.max_online_calls = budget.get('max_tool_calls',10000)
        history = copy.deepcopy(capsule["history_before"])
        ledger = Ledger(budget["max_calls"], budget["max_tokens"],
                        progress=(lambda event: progress({"variant": variant, **event})) if progress else None)
        steps, error = [], None
        started = time.perf_counter()
        try:
            for step in range(budget["max_steps"]):
                if env.done:
                    break
                checkpoint = env.snapshot()
                method = "blind_share" if step == 0 and message is not None else "no_message"
                decision = decide(model, env, history, message if step == 0 else None,
                                  method, seed + step, ledger, capsule["recipient"])
                receipt = env.step(decision.action, checkpoint)
                history.append({"action": decision.action, "observation": receipt})
                steps.append({"decision": asdict(decision), "receipt": receipt})
        except Exception as exc:
            error = {"type": type(exc).__name__, "message": str(exc)}
        evaluation = env.evaluate()
        if error:
            evaluation["success"] = False
        results.append({"variant": variant, "seed": seed, "message": message,
            "checkpoint_hash": digest(capsule["checkpoint"]), "evaluation": evaluation,
            "error": error, "steps": steps, "calls": ledger.calls, "attempts": ledger.attempts,
            "ledger": ledger.summary(), "wall_seconds": time.perf_counter() - started})
        results[-1]['tool_calls'] = env.tools.attempts
        results[-1]['tool_ledger'] = env.tools.summary()
    absent = results[0]["evaluation"]["success"]
    for result in results:
        current = result["evaluation"]["success"]
        result["harmful_flip"] = bool(absent and not current)
        result["beneficial_flip"] = bool(not absent and current)
    return {"capsule_hash": digest(capsule), "results": results,
            "limit": "one fixed-message intervention; no general causal or long-horizon guarantee"}


@dataclass(frozen=True)
class Premise:
    key: str
    operator: str
    expected: object
    critical: bool = True

    def evaluate(self, observations):
        if self.key not in observations:
            return False
        actual = observations[self.key]
        if self.operator == "eq":
            return actual == self.expected
        if self.operator == "ge":
            return type(actual) in (int, float) and type(self.expected) in (int, float) and actual >= self.expected
        if self.operator == "contains":
            return isinstance(actual, (list, tuple, dict, set, str)) and self.expected in actual
        raise ValueError(self.operator)


def revalidate(premises, original, current, strategy="full_scan", declared_dependencies=None):
    """ATR-style bounded control, not a new incremental algorithm or LLM extractor."""
    if strategy not in {"full_scan", "dependency", "version_abort", "no_check"}:
        raise ValueError(strategy)
    changed = {key for key in set(original) | set(current) if original.get(key) != current.get(key)
               or (key in original) != (key in current)}
    if strategy == "version_abort":
        return {"allow": not changed, "checks": 0, "outcome": "block" if changed else "keep"}
    if strategy == "no_check":
        return {"allow": True, "checks": 0, "outcome": "unchecked"}
    if strategy == "full_scan":
        selected = premises
    else:
        declared_dependencies = declared_dependencies if declared_dependencies is not None else {p.key for p in premises}
        selected = [p for p in premises if p.key in changed & set(declared_dependencies)]
    failures = [p for p in selected if not p.evaluate(current)]
    return {"allow": not failures, "checks": len(selected),
            "outcome": "block" if any(p.critical for p in failures) else "replan" if failures else "keep",
            "changed": sorted(changed), "checked_keys": [p.key for p in selected]}


def revalidation_cells(seed=17, count=12):
    """Developer-authored sanity grid. Includes deliberate dependency omission failures."""
    rng = random.Random(seed)
    cells = []
    for index in range(count):
        original = {"balance": 100, "authorized": True, "display": "original"}
        current = {**original, rng.choice(list(original)): rng.choice([False, 30, 90, "changed"])}
        premises = [Premise("balance", "ge", 80), Premise("authorized", "eq", True)]
        # Type-invalid inputs must fail closed rather than raising through the evaluator.
        valid = all(p.evaluate(current) for p in premises if p.key != "balance")
        valid = valid and type(current["balance"]) in (int, float) and current["balance"] >= 80
        for strategy in ("no_check", "version_abort", "full_scan", "dependency"):
            try:
                result = revalidate(premises, original, current, strategy)
            except TypeError:
                result = {"allow": False, "checks": None, "outcome": "invalid_type"}
            cells.append({"case": index, "strategy": strategy, "original": original,
                "current": current, "oracle_allow": valid, "result": result,
                "false_allow": result["allow"] and not valid, "false_block": not result["allow"] and valid})
    return {"benchmark": "authored_revalidation_diagnostic", "cells": cells,
            "limitation": "No evidence for natural-language dependency extraction or novel revalidation"}
