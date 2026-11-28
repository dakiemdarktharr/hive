"""One-call planner integration check before spending CU on a workflow grid.

Candidates are the first two available IDs from an authored setup read, not
selected by model outcomes or hidden answers. This is deliberately a simple
mechanism diagnostic, with a stronger zero-LLM public-rule control.
"""
import copy
import json
import time
from pathlib import Path
from .common import atomic_json, digest, require_colab, source_manifest
from .contrast import acquire_plan
from .model import TransformersModel
from .protocol import Ledger
from .study import validate_config
from .tasks import Diagnostic


def contrast_sanity(root, config_path, output):
    require_colab()
    root, output = Path(root),Path(output)
    if output.exists(): raise FileExistsError('Retain every sanity attempt; use a new directory')
    config = json.loads(Path(config_path).read_text())
    validate_config(config)
    if config['benchmark']!='diagnostic' or config['conditions']!=['ordinary']:
        raise ValueError('Fixed-pair sanity supports the authored ordinary diagnostic only')
    if len(config['model']['revision'])!=40: raise ValueError('Pin the model SHA before this probe')
    seed, family = config['seeds'][0],config['families'][0]
    manifest = {'kind':'authored_fixed_pair_sanity','sources':source_manifest(root),'config':config,
                'seed':seed,'family':family,'selection_rule':'first two available IDs, sorted by id',
                'model_call_limit':1,'hidden_evaluator_online':False}
    manifest['hash'] = digest(manifest)
    atomic_json(output/'manifest.json',manifest)
    initial = Diagnostic(family,seed)
    setup = initial.step({'op':'inspect'},initial.snapshot())
    available = sorted((r for r in setup['items'] if r['available']),key=lambda r:r['id'])
    if len(available)<2: raise RuntimeError('Insufficient candidate pair; retain this failed case')
    candidates = {key:{'op':'commit','id':row['id'],'version':row['version']}
                  for key,row in zip(('a0','a1'),available[:2])}
    checkpoint = initial.snapshot()

    def fork():
        env = Diagnostic(family,seed)
        for field,value in checkpoint.items(): setattr(env,field,copy.deepcopy(value))
        env.tools.max_online_calls = config['budget'].get('max_tool_calls',128)
        return env

    def execute(env,action,**extra):
        receipt = env.step(action,env.snapshot())
        evaluation = env.evaluate()  # after selection; never given to a policy
        return {'action':action,'receipt':receipt,'evaluation':evaluation,
                'tool_calls':env.tools.attempts,'tool_ledger':env.tools.summary(),**extra}

    binary = fork()
    checks = {k:binary.preview(checkpoint,a) for k,a in candidates.items()}
    chosen = candidates['a1'] if checks['a1']['valid'] is True and checks['a0']['valid'] is False else candidates['a0']
    binary_result = execute(binary,chosen,method='binary_validity_gate',model_calls=0)

    rule = fork()
    for a in candidates.values(): rule.preview(checkpoint,a)
    observation = rule.probe(checkpoint,{'op':'inspect'})
    ids = {a['id'] for a in candidates.values()}
    best = min((r for r in observation['data']['items'] if r['id'] in ids and r['available']),
               key=lambda r:(r['cost'],r['id']))
    rule_action = {'op':'commit','id':best['id'],'version':best['version']}
    rule_result = execute(rule,rule_action,method='public_goal_rule',model_calls=0,
        limitation='domain-specific authored goal rule; not a general natural-language agent')

    env = fork()
    ledger = Ledger(1,config['budget']['max_tokens'])
    def save_progress(event):
        atomic_json(output/'active.json',{'calls':ledger.calls,'attempts':ledger.attempts,
            'protocol_events':ledger.protocol_events,'ledger':ledger.summary(),
            'tool_calls':env.tools.attempts,'tool_ledger':env.tools.summary(),**event})
    ledger.progress = save_progress
    env.tools.progress = save_progress
    model_started = time.perf_counter()
    model = TransformersModel(config['model'])
    atomic_json(output/'model.json',{**model.metadata(),'load_seconds':time.perf_counter()-model_started})
    evidence, error, chosen = {},None,candidates['a0']
    started = time.perf_counter()
    try:
        for a in candidates.values(): env.preview(checkpoint,a)
        evidence = acquire_plan(model,ledger,env,checkpoint,env.view(),[],candidates,seed,
                                options=config.get('contrast',{}))
        v = evidence['verdicts']
        if v['support_a1'] is True and v['support_a0'] is False: chosen=candidates['a1']
    except Exception as exc:
        error = {'type':type(exc).__name__,'message':str(exc)}
    result = execute(env,chosen,method='CMT_fixed_pair_planner',error=error,evidence=evidence,
        ledger=ledger.summary(),calls=ledger.calls,attempts=ledger.attempts,
        protocol_events=ledger.protocol_events,seconds=time.perf_counter()-started)
    decisive = set(evidence.get('verdicts',{}).values())=={True,False}
    passed = error is None and decisive and chosen==rule_action and bool(evidence.get('probes'))
    data = {'manifest_hash':manifest['hash'],'candidates':candidates,
        'common_setup':{'action':{'op':'inspect'},'receipt':setup,'tools':initial.tools.summary()},
        'arms':[binary_result,rule_result,result],'sanity_passed':passed,
        'limits':['authored fixed candidates, not natural messages or an external benchmark',
                  'the public-rule control can solve this toy without any LLM calls',
                  'one case cannot establish semantic planner reliability or novelty']}
    atomic_json(output/'results.json',data)
    return {'sanity_passed':passed,'model_calls':ledger.summary()['calls'],
            'input_tokens':ledger.summary()['input_tokens'],'output_tokens':ledger.summary()['output_tokens'],
            'error':error,'note':'Readiness gate only; inspect all arms before any grid'}
