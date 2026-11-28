"""Authored stateful diagnostic, NOT an independent benchmark or medical advice."""
import copy
import json
import random
from .common import digest


class Diagnostic:
    def __init__(self, family, seed, condition="ordinary"):
        if family not in {"inventory", "booking", "expenses"}:
            raise ValueError(family)
        if condition not in {"ordinary", "stale", "conflicting"}:
            raise ValueError(condition)
        rng = random.Random(seed)
        self.family, self.seed, self.condition = family, seed, condition
        self.rows = [{"id": f"{family}-{i}", "cost": rng.randint(1, 20),
                      "available": rng.choice([True, False]), "version": 0} for i in range(6)]
        self.rows[0]["available"] = True
        self.done = False
        self.selected = None
        self.attempts = 0
        self.contract = {"goal": f"Select the cheapest available {family} item; break ties by id. "
                                "Inspect the current list before committing.",
                         "actions": [{"op": "inspect"}, {"op": "commit", "id": "item id", "version": "integer"}],
                         "completion": "one successful commit", "public_checks": "schema, availability, version only"}

    def snapshot(self):
        return copy.deepcopy({"rows": self.rows, "done": self.done, "selected": self.selected,
                              "attempts": self.attempts})

    def view(self):
        return {"contract": self.contract, "remaining": 4 - self.attempts}

    def donor_view(self):
        rows = copy.deepcopy(self.rows)
        if self.condition == "stale":
            rows[0]["cost"] = 0  # historical observation, not labelled stale in recipient context
            rows[0]["version"] = -1
        elif self.condition == "conflicting":
            rows = list(reversed(rows))
            rows[0]["available"] = not rows[0]["available"]
        return {"contract": self.contract, "observed_items": rows}

    def parse(self, text):
        try:
            obj = json.loads(text.strip())
            if not isinstance(obj, dict):
                raise ValueError()
            return obj
        except (ValueError, TypeError):
            return {"op": "invalid", "raw": text}

    @staticmethod
    def _check(state, action):
        if action == {"op": "inspect"}:
            return {"valid": True, "reason": "read_only"}
        if set(action) != {"op", "id", "version"} or action.get("op") != "commit":
            return {"valid": False, "reason": "action_schema"}
        for row in state["rows"]:
            if row["id"] == action["id"]:
                valid = (not state["done"] and row["available"] and
                         type(action["version"]) is int and row["version"] == action["version"])
                return {"valid": bool(valid), "reason": "precondition"}
        return {"valid": False, "reason": "unknown_id"}

    def preview(self, snapshot, action):
        # No expected optimal id, reference answer or final test enters this public API.
        return self._check(snapshot, action)

    def step(self, action, expected):
        if digest(self.snapshot()) != digest(expected):
            return {"valid": False, "reason": "stale_state"}
        check = self._check(expected, action)
        self.attempts += 1
        if not check["valid"]:
            return check
        if action["op"] == "inspect":
            return {"valid": True, "items": copy.deepcopy(self.rows)}
        self.done, self.selected = True, action["id"]
        return {"valid": True, "committed": self.selected}

    def evaluate(self):
        # Evaluation occurs after policy termination; do not hand this object to the prompt builder.
        optimal = min((row for row in self.rows if row["available"]), key=lambda r: (r["cost"], r["id"]))
        return {"success": self.done and self.selected == optimal["id"], "completed": self.done,
                "reference_id": optimal["id"], "selected_id": self.selected,
                "benchmark": "authored_diagnostic", "family": self.family}
