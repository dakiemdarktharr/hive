"""Finite contrast DSL and costed public probes; no Python from model output.

Grounding here means a quoted public goal and traceable candidate operands. It
does NOT certify semantic entailment of the goal. The final evaluator is offline.
"""
import copy
import json
import math
import random
import re
import time
from .common import canonical, digest
from .parsing import action_object


UNKNOWN = object()
OPS = {'eq','ne','lt','le','gt','ge','contains','exists'}


def at_path(value, path):
    for part in path:
        if isinstance(value, dict) and isinstance(part, str) and part in value:
            value = value[part]
        elif isinstance(value, list) and type(part) is int and 0 <= part < len(value):
            value = value[part]
        else:
            return UNKNOWN
    return value


def _finite(value):
    if isinstance(value, float) and not math.isfinite(value):
        raise ValueError('non_finite_literal')
    if isinstance(value, dict):
        for v in value.values(): _finite(v)
    elif isinstance(value, list):
        for v in value: _finite(v)


def operand(value, evidence, candidates, public, item=UNKNOWN):
    if 'value' in value: return value['value']
    if 'probe' in value:
        source = evidence.get(value['probe'], UNKNOWN)
    elif 'candidate' in value:
        source = candidates.get(value['candidate'], UNKNOWN)
    elif 'item' in value:
        source = item
    else:
        source = public
    result = UNKNOWN if source is UNKNOWN else at_path(source,value.get('path',[]))
    if 'where' in value:
        if not isinstance(result,list): return UNKNOWN
        expected = operand(value['where']['equals'],evidence,candidates,public)
        if expected is UNKNOWN: return UNKNOWN
        matches = [item for item in result if isinstance(item,dict)
                   and type(item.get(value['where']['field'])) is type(expected)
                   and item.get(value['where']['field'])==expected]
        if len(matches)!=1: return UNKNOWN
        result = at_path(matches[0],value['select'])
    return result


def predicate(node, evidence, candidates, public, item=UNKNOWN):
    """Kleene three-valued rules: unavailable evidence never becomes a pass."""
    if 'all' in node or 'any' in node:
        key = 'all' if 'all' in node else 'any'
        values = [predicate(v,evidence,candidates,public,item) for v in node[key]]
        if key == 'all':
            return False if False in values else None if None in values else True
        return True if True in values else None if None in values else False
    if 'not' in node:
        result = predicate(node['not'],evidence,candidates,public,item)
        return None if result is None else not result
    if 'any_row' in node or 'all_row' in node:
        key = 'any_row' if 'any_row' in node else 'all_row'
        rows = operand(node[key]['source'],evidence,candidates,public,item)
        if not isinstance(rows,list) or len(rows)>128: return None
        values = [predicate(node[key]['predicate'],evidence,candidates,public,row) for row in rows]
        if key=='any_row': return True if True in values else None if None in values else False
        return False if False in values else None if None in values else True
    left = operand(node['left'], evidence, candidates, public,item)
    right = operand(node.get('right', {'value':None}), evidence, candidates, public,item)
    if left is UNKNOWN or (node['op'] != 'exists' and right is UNKNOWN): return None
    op = node['op']
    if op == 'exists': return left is not None
    numeric = type(left) in (int,float) and type(right) in (int,float)
    if numeric and any(type(v) is float and not math.isfinite(v) for v in (left,right)): return None
    if op in {'eq','ne'}:
        same = (type(left) is type(right) or numeric) and left == right
        return same if op == 'eq' else not same
    if op in {'lt','le','gt','ge'}:
        if not numeric: return None
        return {'lt':lambda:left<right,'le':lambda:left<=right,
                'gt':lambda:left>right,'ge':lambda:left>=right}[op]()
    if op == 'contains':
        if not isinstance(left,(list,dict,str)): return None
        try: return right in left
        except (TypeError,ValueError): return None
    raise ValueError(op)


def references(node, kind):
    if isinstance(node, dict):
        found = {node[kind]} if kind in node else set()
        for value in node.values(): found |= references(value, kind)
        return found
    if isinstance(node, list):
        return set().union(*(references(v,kind) for v in node)) if node else set()
    return set()


def _validate_operand(value, probes):
    if not isinstance(value, dict): raise ValueError('operand_must_be_object')
    if set(value) == {'value'}:
        _finite(value['value'])
        return
    roots = set(value) & {'probe','candidate','public','item'}
    if len(roots)!=1 or set(value)-roots-{'path','where','select'}: raise ValueError('invalid_operand')
    root = next(iter(roots))
    if root=='probe' and (not isinstance(value[root],str) or value[root] not in probes): raise ValueError('unknown_probe')
    if root=='candidate' and (not isinstance(value[root],str) or value[root] not in {'a0','a1'}): raise ValueError('unknown_candidate')
    if root=='public' and value[root] is not True: raise ValueError('invalid_public_root')
    if root=='item' and value[root] is not True: raise ValueError('invalid_item_root')
    path = value.get('path',[])
    if not isinstance(path,list) or len(path)>12 or any(type(p) not in (int,str) for p in path):
        raise ValueError('invalid_path')
    if 'where' in value or 'select' in value:
        where, select = value.get('where'), value.get('select')
        if not isinstance(where,dict) or set(where)!={'field','equals'} or not isinstance(where['field'],str):
            raise ValueError('invalid_selector')
        if not isinstance(select,list) or len(select)>12 or any(type(p) not in (int,str) for p in select):
            raise ValueError('invalid_selector_path')
        if not isinstance(where['equals'],dict) or set(where['equals']) & {'where','select','probe'}:
            raise ValueError('selector_value_must_be_public_or_candidate')
        _validate_operand(where['equals'],probes)


def _validate_predicate(node, probes, depth=0):
    if depth>8 or not isinstance(node,dict): raise ValueError('invalid_predicate_depth')
    if len(node)==1 and ('all' in node or 'any' in node):
        values = next(iter(node.values()))
        if not isinstance(values,list) or not 1 <= len(values) <= 8: raise ValueError('invalid_boolean_arity')
        for child in values: _validate_predicate(child,probes,depth+1)
    elif set(node)=={'not'}:
        _validate_predicate(node['not'],probes,depth+1)
    elif len(node)==1 and ('any_row' in node or 'all_row' in node):
        spec = next(iter(node.values()))
        if not isinstance(spec,dict) or set(spec)!={'source','predicate'}: raise ValueError('invalid_row_quantifier')
        _validate_operand(spec['source'],probes)
        _validate_predicate(spec['predicate'],probes,depth+1)
    else:
        op = node.get('op')
        expected = {'op','left'} if op=='exists' else {'op','left','right'}
        if not isinstance(op,str) or op not in OPS or set(node)!=expected: raise ValueError('invalid_predicate_operator')
        _validate_operand(node['left'],probes)
        if 'right' in node: _validate_operand(node['right'],probes)


def validate_plan(plan, public, single=False, history=None, candidates=None):
    keys = {'goal_quote','probes','refute'} if single else {'goal_quote','probes','support_a0','support_a1'}
    if not isinstance(plan,dict) or set(plan)!=keys: raise ValueError('plan_schema')
    _finite(plan)
    quote = plan['goal_quote']
    goal = public.get('contract',{}).get('instruction',public.get('contract',{}).get('goal',''))
    if not isinstance(quote,str) or len(quote)<8 or quote not in goal: raise ValueError('goal_quote_not_grounded')
    probes = plan['probes']
    if not isinstance(probes,list) or not 1<=len(probes)<=8: raise ValueError('invalid_probe_count')
    ids = set()
    for query in probes:
        if not isinstance(query,dict) or set(query)!={'id','action'}: raise ValueError('probe_schema')
        if not isinstance(query['id'],str) or not query['id'] or query['id'] in ids: raise ValueError('duplicate_probe_id')
        if not isinstance(query['action'],dict): raise ValueError('probe_action_schema')
        ids.add(query['id'])
    targets = ['refute'] if single else ['support_a0','support_a1']
    for target in targets:
        _validate_predicate(plan[target],ids)
        candidate = 'a1' if single else target[-2:]
        if candidate not in references(plan[target],'candidate'): raise ValueError('candidate_not_grounded')
        if not references(plan[target],'probe'): raise ValueError('missing_evidence_dependency')
    context = canonical({'public':public,'history':history or [],'candidates':candidates or {}})
    def ground_literals(node):
        if isinstance(node,dict):
            if set(node)=={'value'}:
                def grounded(value):
                    if value is None or type(value) is bool: return True
                    if isinstance(value,str): return value in context
                    if type(value) in (int,float):
                        return re.search(r'(?<![\w.])'+re.escape(str(value))+r'(?![\w.])',context) is not None
                    if isinstance(value,list): return all(grounded(v) for v in value)
                    if isinstance(value,dict): return all(grounded(k) and grounded(v) for k,v in value.items())
                    return False
                if not grounded(node['value']): raise ValueError('literal_not_grounded_in_public_context')
            for child in node.values(): ground_literals(child)
        elif isinstance(node,list):
            for child in node: ground_literals(child)
    for target in targets: ground_literals(plan[target])
    return copy.deepcopy(plan)


def plan_prompt(public, history, candidates, single=False):
    action = {'op':'inspect'} if isinstance(public.get('contract',{}).get('actions'),list) else {
        'app':'api_docs','api':'show_api_doc','arguments':{'app_name':'example_app','api_name':'example_read'}}
    shape = {'goal_quote':'exact quote of at least 8 characters from the public task goal',
             'probes':[{'id':'p0','action':action}]}
    example = {'op':'eq','left':{'probe':'p0','path':['id']},
               'right':{'candidate':'a1','path':['arguments','id']}}
    if single: shape['refute'] = example
    else:
        shape['support_a0'] = {**example,'right':{'candidate':'a0','path':['arguments','id']}}
        shape['support_a1'] = example
    return ('Register public tests BEFORE acquiring new evidence. Return exactly one JSON object. '
            'No Python, confidence score, hidden evaluator, or reference answer. A quoted goal is provenance, not proof. '
            'Use only documented read-only API calls; the gateway rejects other methods. '
            'Each predicate must reference its candidate and a probe. Paths are lists of dict keys or array indices. '
            'Operands: {value:literal}, {probe:id,path:[...]}, {candidate:a0|a1,path:[...]}, '
            '{public:true,path:[...]}. Predicate ops: eq,ne,lt,le,gt,ge,contains,exists. '
            'To select a unique array row, add where:{field:KEY,equals:OPERAND},select:[FIELD] to a probe operand. '
            'The where value must use a candidate, public context, or literal; ambiguous/missing matches are unknown. '
            'Quantifiers: {any_row:{source:OPERAND,predicate:PREDICATE}} or all_row; use {item:true,path:[...]} inside. '
            'Quantifiers range over the observed array only, at most 128 rows; do not assume a paginated result is complete. '
            'Boolean nodes: {all:[...]}, {any:[...]}, {not:predicate}. Missing fields are unknown. '
            + ('refute must be true only if public evidence contradicts the pending action a1. '
               if single else 'support_a0/support_a1 must encode opposing, goal-relevant conditions distinguishing the actions. ')
            + 'Maximum 8 probes. Do not invent observations. Schema example (adapt actual paths and actions): '
            + canonical(shape) + '\nPUBLIC CONTEXT:\n'
            + canonical({'view':public,'history':history,'candidates':candidates}) + '\nTEST PLAN JSON:\n')


def run_plan(plan, env, snapshot, public, candidates, policy='targeted', seed=0, max_probes=3,
             max_probe_api_calls=48, single=False, progress=None):
    """Unresolved predicate coverage / declared API cost is a heuristic, not EVSI."""
    if policy not in {'targeted','random','full_scan'}: raise ValueError(policy)
    rng = random.Random(seed)
    evidence, events, attempted = {}, [], set()
    unique = {}
    for query in plan['probes']:
        unique.setdefault(digest(query['action']),[]).append(query['id'])
    charged = 0

    def verdicts():
        if single: return {'refute':predicate(plan['refute'],evidence,candidates,public)}
        return {name:predicate(plan[name],evidence,candidates,public) for name in ('support_a0','support_a1')}

    for _ in range(max_probes):
        verdict = verdicts()
        decisive = verdict['refute'] is not None if single else set(verdict.values())=={True,False}
        if decisive and policy!='full_scan': break
        eligible, queued = [], set()
        for query in plan['probes']:
            key = digest(query['action'])
            if key in attempted or key in queued: continue
            queued.add(key)
            cost = env.probe_cost(snapshot,query['action'])
            if type(cost) is not int or cost<1 or charged+cost>max_probe_api_calls: continue
            tools = getattr(env,'tools',None)
            if tools and tools.online_calls+cost>tools.max_online_calls: continue
            targets = ['refute'] if single else [k for k,v in verdict.items() if v is None]
            relevance = sum(len(references(plan[k],'probe') & set(unique[key])) for k in targets)
            if policy=='full_scan' or relevance:
                eligible.append((relevance/cost,query['id'],query,cost))
        if not eligible: break
        _,_,query,cost = rng.choice(eligible) if policy=='random' else sorted(eligible,key=lambda q:(-q[0],q[1]))[0]
        key = digest(query['action']); attempted.add(key)
        started = time.perf_counter()
        event = {'probe_id':query['id'],'aliases':unique[key], 'action':query['action'],
                 'state_hash':digest(snapshot),'reserved_api_calls':cost,'status':'started'}
        events.append(event)
        if progress: progress({'probes':events})
        before = getattr(env,'api_invocations',None)
        try:
            output = env.probe(snapshot,query['action'])
            if env.snapshot()!=snapshot: raise RuntimeError('probe_mutated_live_state')
            event.update(status='completed',result=output)
            if output.get('valid') is True and output.get('data_available') is True:
                for alias in unique[key]: evidence[alias] = output['data']
        except (TimeoutError,ValueError,RuntimeError) as exc:
            event.update(status='failed',error={'type':type(exc).__name__,'message':str(exc)})
            if 'mutated_live_state' in str(exc): raise
        finally:
            after = getattr(env,'api_invocations',None)
            used = after-before if type(before) is int and type(after) is int else cost
            charged += used
            event.update(actual_api_calls=used,seconds=time.perf_counter()-started)
            if used>cost: raise RuntimeError('probe_api_reservation_underestimated')
            if progress: progress({'probes':events})
    return {'verdicts':verdicts(),'probes':events,'api_calls':charged,'plan_hash':digest(plan),
            'policy':policy,'grounding_limit':'public quote/candidate provenance; semantic mapping remains fallible'}


def acquire_plan(model, ledger, env, snapshot, public, history, candidates, seed,
                 policy='targeted', single=False, options=None):
    from .protocol import compact_history
    options = options or {}
    raw = ledger.call(model,plan_prompt(public,compact_history(history),candidates,single),seed,'contrast_plan')
    plan = validate_plan(action_object(raw),public,single,history,candidates)
    # This immutable registration precedes every new public probe in this decision.
    registered = {'plan':plan,'plan_hash':digest(plan),'state_hash':digest(snapshot),
                  'candidate_hash':digest(candidates),'status':'registered_before_probes',
                  'tool_attempts_before':getattr(env,'api_invocations',None)}
    ledger.protocol_events.append(registered)
    ledger.emit('contrast_plan_registered')
    execution = {'plan_hash':digest(plan),'status':'probe_execution','probes':[]}
    ledger.protocol_events.append(execution)
    def record_probe(event):
        execution.update(event)
        ledger.emit('contrast_probe_progress')
    try:
        result = run_plan(plan,env,snapshot,public,candidates,policy,seed,single=single,
                          max_probes=options.get('max_probes',3),
                          max_probe_api_calls=options.get('max_probe_api_calls',48),progress=record_probe)
    except BaseException as exc:
        execution.update(status='failed',error={'type':type(exc).__name__,'message':str(exc)})
        ledger.emit('contrast_probe_failed')
        raise
    execution.update(status='completed',verdicts=result['verdicts'],api_calls=result['api_calls'])
    ledger.emit('contrast_probe_completed')
    return {**result,'registration':registered}
