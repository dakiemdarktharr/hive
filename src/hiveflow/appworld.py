"""Experimental adapter to the official AppWorld SDK.

Only structured API calls are generated. Forks replay committed calls in a fresh world.
This is slower than native snapshots, but avoids treating DB-only snapshots as full Python
kernel snapshots. Every replay API invocation is charged. Validate replay equality before
using results. No Docker/physical-host/OS sandbox claim is made.
"""
import copy
import json
import re
import uuid
from .common import digest
from .parsing import action_object
from .tools import ToolLedger


class AppWorldEnvironment:
    def __init__(self, task_id, seed, max_interactions=120):
        from appworld import AppWorld
        self.World = AppWorld
        self.task_id, self.seed = task_id, seed
        self.max_interactions = max_interactions
        self.actions, self.outputs = [], []
        self.done = False
        self.tools = ToolLedger()
        self.world = None
        with self._fresh() as world:
            instruction = world.task.instruction
        self.contract = {"instruction": instruction,
            "actions": {"app": "app name", "api": "API name", "arguments": {}},
            "discovery": "Call api_docs.show_app_descriptions, show_api_descriptions, show_api_doc; inspect documentation first.",
            "public_checks": "SDK call errors only, not final benchmark correctness",
            "completion": "supervisor.complete_task"}

    def _fresh(self):
        return self.World(task_id=self.task_id, experiment_name="hiveflow-" + uuid.uuid4().hex,
            random_seed=self.seed, load_ground_truth=False, raise_on_unsafe_syntax=True,
            raise_on_unsafe_execution=True, max_interactions=self.max_interactions)

    def snapshot(self):
        return copy.deepcopy({"task_id": self.task_id, "actions": self.actions,
                              "outputs": self.outputs, "done": self.done})

    def view(self):
        return {"contract": self.contract}

    def donor_view(self):
        return self.view()

    def parse(self, text):
        try:
            action = action_object(text)
            if set(action) != {"app", "api", "arguments"} or not isinstance(action["arguments"], dict):
                raise ValueError()
            if any(not isinstance(action[k], str) or not re.fullmatch(r"[a-zA-Z][a-zA-Z0-9_]*", action[k])
                   for k in ("app", "api")):
                raise ValueError()
            return action
        except (ValueError, TypeError):
            return {"op": "invalid", "raw": text}

    @property
    def api_invocations(self):
        return len(self.tools.attempts)

    def _execute(self, world, action, phase='online', label='api'):
        if self.parse(json.dumps(action)) != action or set(action) != {"app", "api", "arguments"}:
            return {"valid": False, "reason": "action_schema"}
        # JSON->Python repr prevents strings from becoming executable source fragments.
        code = ('import json\n' + f"print(json.dumps(apis.{action['app']}.{action['api']}(**{repr(action['arguments'])}), ensure_ascii=False, allow_nan=False))")
        def execute():
            output = world.execute(code)
            try:
                data = json.loads(output)
            except (ValueError,TypeError):
                return {'valid':False,'data_available':False,'reason':'tool_execution_or_output_contract', 'output':output}
            return {'valid':True,'data_available':True,'data':data,'output':output}
        return self.tools.call(action,execute,phase=phase,label=label)

    def _replay(self, world, snapshot, phase='online'):
        for action, expected in zip(snapshot["actions"], snapshot["outputs"], strict=True):
            output = self._execute(world, action,phase=phase,label='replay')
            if output != expected:
                raise RuntimeError("AppWorld replay diverged; paired branches are not comparable")

    def preview(self, snapshot, action):
        if digest(self.snapshot()) != digest(snapshot):
            raise RuntimeError('AppWorld stale preview checkpoint')
        with self._fresh() as world:
            self._replay(world, snapshot)
            return self._execute(world, action,label='public_preview')

    def probe_cost(self, snapshot, action):
        # Replay + trusted API-doc lookup, then replay + target. Reservations are
        # upper bounds because invalid historical calls may never invoke the SDK.
        return 2*(len(snapshot['actions'])+1)

    def probe(self, snapshot, action):
        if digest(self.snapshot()) != digest(snapshot):
            raise RuntimeError('AppWorld stale probe checkpoint')
        if self.parse(json.dumps(action)) != action or set(action)!={'app','api','arguments'}:
            return {'valid':False,'data_available':False,'reason':'probe_action_schema'}
        doc_action = {'app':'api_docs','api':'show_api_doc',
                      'arguments':{'app_name':action['app'],'api_name':action['api']}}
        with self._fresh() as world:
            self._replay(world,snapshot)
            doc = self._execute(world,doc_action,label='probe_capability_lookup')
        specification = doc.get('data')
        if not doc['valid'] or not isinstance(specification,dict) or specification.get('method')!='GET':
            return {'valid':False,'data_available':False,'reason':'documented_GET_required',
                    'documentation':doc}
        # GET is the official documented capability, not a claim that arbitrary
        # backend code is proven pure. Even target calls run in a discarded fork.
        with self._fresh() as world:
            self._replay(world,snapshot)
            result = self._execute(world,action,label='contrast_probe')
        return {**result,'capability':{'method':'GET','documentation':specification,
                'scope':'official documented GET in isolated replay; no general purity proof'}}

    def step(self, action, expected):
        if digest(self.snapshot()) != digest(expected):
            raise RuntimeError("AppWorld stale checkpoint")
        with self._fresh() as world:
            self._replay(world, expected)
            result = self._execute(world, action,label='live')
        # Preserve invalid calls too: tool error feedback is part of the trajectory.
        self.actions.append(action)
        self.outputs.append(result)
        if result["valid"] and action.get("app") == "supervisor" and action.get("api") == "complete_task":
            self.done = True
        return result

    def evaluate(self):
        # This method runs after the policy ends, in a fresh world with evaluation access.
        # Keep SDK test reports separate; success parsing is an explicit compatibility gate.
        with self.World(task_id=self.task_id, experiment_name="hiveflow-eval-" + uuid.uuid4().hex,
                        random_seed=self.seed, load_ground_truth=True,
                        max_interactions=self.max_interactions) as world:
            self._replay(world, self.snapshot(),phase='evaluation')
            tracker = world.evaluate()
            raw = tracker.to_dict() if hasattr(tracker, "to_dict") else None
            success = getattr(tracker, "success", None)
            if type(success) is not bool:
                raise RuntimeError("AppWorld evaluator contract changed: inspect TestTracker.success before campaign")
        return {"success": success, "completed": self.done, "benchmark": "AppWorld",
                "task_id": self.task_id, "official_evaluator": raw,
                "api_invocations_including_all_replay": self.api_invocations}
