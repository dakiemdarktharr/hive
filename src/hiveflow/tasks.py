"""Authored stateful diagnostic, NOT an independent benchmark or medical advice."""
import copy
import json
import random
from .common import digest
from .parsing import action_object
from .tools import ToolLedger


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
        self.inspected = False
        self.tools = ToolLedger()
        self.contract = {"goal": f"Select the cheapest available {family} item; break ties by id. "
                                "Inspect the current list before committing.",
                         "actions": [{"op": "inspect"}, {"op": "commit", "id": "observed-item-id", "version": 0}],
                         "required_fields": {"inspect": ["op"], "commit": ["op", "id", "version"]},
                         "argument_rule": "Every commit MUST include version as an integer copied from the inspected item, as well as op and id. Do not omit required fields.",
                         "observation_schema": {'inspect':{'valid':'boolean','items':[
                             {'id':'string','cost':'integer','available':'boolean','version':'integer'}]},
                             'inspect_scope':'complete current list; no pagination'},
                         "completion": "one successful commit", "public_checks": "schema, availability, version only"}

    def snapshot(self):
        return copy.deepcopy({"rows": self.rows, "done": self.done, "selected": self.selected,
                              "attempts": self.attempts, "inspected": self.inspected})

    def view(self):
        return {"contract": self.contract, "remaining": 4 - self.attempts,
                "phase": "choose_and_commit" if self.inspected else "inspection_required",
                "next_step": ("Choose the cheapest available item from history. Return a commit with ALL required fields: op, id, and integer version from that item."
                              if self.inspected else "Inspect the current items before making a commitment.")}

    def donor_view(self):
        rows = copy.deepcopy(self.rows)
        if self.condition == "stale":
            rows[0]["cost"] = 0  # historical observation, not labelled stale in recipient context
            rows[0]["version"] = -1
        elif self.condition == "conflicting":
            rows = list(reversed(rows))
            rows[0]["available"] = not rows[0]["available"]
        return {"contract": self.contract, "observed_items": rows,
                "recipient_has_inspected": self.inspected}

    def parse(self, text):
        return action_object(text)

    @staticmethod
    def _check(state, action):
        if action == {"op": "inspect"}:
            return {"valid": True, "reason": "read_only"}
        if set(action) != {"op", "id", "version"} or action.get("op") != "commit":
            return {"valid": False, "reason": "action_schema",
                    "required_commit_fields": ["op", "id", "version"],
                    "version_rule": "integer copied from the inspected item"}
        for row in state["rows"]:
            if row["id"] == action["id"]:
                valid = (not state["done"] and state["inspected"] and row["available"] and
                         type(action["version"]) is int and row["version"] == action["version"])
                return {"valid": bool(valid), "reason": "precondition"}
        return {"valid": False, "reason": "unknown_id"}

    def preview(self, snapshot, action):
        # No expected optimal id, reference answer or final test enters this public API.
        return self.tools.call(action,lambda:self._check(snapshot,action),label='public_preview')

    @property
    def api_invocations(self):
        return len(self.tools.attempts)

    def probe_cost(self, snapshot, action):
        return 1

    def probe(self, snapshot, action):
        if digest(self.snapshot()) != digest(snapshot):
            raise RuntimeError('stale_probe_checkpoint')
        if action != {'op':'inspect'}:
            return {'valid':False,'data_available':False,'reason':'probe_not_read_only'}
        return self.tools.call(action,lambda:{'valid':True,'data_available':True,
            'data':{'items':copy.deepcopy(snapshot['rows'])},
            'capability':{'method':'READ','basis':'authored inspect contract'}},label='contrast_probe')

    def step(self, action, expected):
        return self.tools.call(action,lambda:self._step(action,expected),label='live')

    def _step(self, action, expected):
        if digest(self.snapshot()) != digest(expected):
            return {"valid": False, "reason": "stale_state"}
        check = self._check(expected, action)
        self.attempts += 1
        if not check["valid"]:
            return check
        if action["op"] == "inspect":
            self.inspected = True
            return {"valid": True, "items": copy.deepcopy(self.rows)}
        self.done, self.selected = True, action["id"]
        return {"valid": True, "committed": self.selected}

    def evaluate(self):
        # Evaluation occurs after policy termination; do not hand this object to the prompt builder.
        optimal = min((row for row in self.rows if row["available"]), key=lambda r: (r["cost"], r["id"]))
        return {"success": self.done and self.inspected and self.selected == optimal["id"], "completed": self.done,
                "inspection_contract_satisfied": self.inspected,
                "reference_id": optimal["id"], "selected_id": self.selected,
                "benchmark": "authored_diagnostic", "family": self.family}
