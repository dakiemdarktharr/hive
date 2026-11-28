import copy
import json
import pytest
from hiveflow.common import digest
from hiveflow.contrast import predicate, validate_plan, run_plan, acquire_plan
from hiveflow.model import ScriptedModel
from hiveflow.protocol import Ledger, decide
from hiveflow.tasks import Diagnostic
from hiveflow.tools import ToolLedger


PUBLIC = {'contract':{'goal':'Select the cheapest available item; break ties by id.'}}
CANDIDATES = {'a0':{'id':'expensive'},'a1':{'id':'cheap'}}


def plan():
    return {'goal_quote':'Select the cheapest available item',
        'probes':[{'id':'both','action':{'read':'both'}},
                  {'id':'only0','action':{'read':'only0'}},
                  {'id':'unused','action':{'read':'unused'}}],
        'support_a0':{'any':[
            {'op':'eq','left':{'probe':'both','path':['best']},'right':{'candidate':'a0','path':['id']}},
            {'op':'eq','left':{'probe':'only0','path':['best']},'right':{'candidate':'a0','path':['id']}}]},
        'support_a1':{'op':'eq','left':{'probe':'both','path':['best']},'right':{'candidate':'a1','path':['id']}}}


class Reads:
    """Authored unit fixture; not an external benchmark or LLM result."""
    def __init__(self):
        self.state = {'version':0}
        self.tools = ToolLedger()
        self.on_read = None
    @property
    def api_invocations(self): return len(self.tools.attempts)
    def snapshot(self): return copy.deepcopy(self.state)
    def probe_cost(self,state,action): return 1
    def probe(self,state,action):
        if self.on_read: self.on_read()
        return self.tools.call(action,lambda:{'valid':True,'data_available':True,'data':{'best':'cheap'}})


def test_missing_fields_and_non_numeric_values_remain_unknown():
    p = {'op':'lt','left':{'probe':'x','path':['cost']},'right':{'value':3}}
    assert predicate(p,{},CANDIDATES,PUBLIC) is None
    assert predicate(p,{'x':{'cost':True}},CANDIDATES,PUBLIC) is None
    assert predicate(p,{'x':{'cost':float('nan')}},CANDIDATES,PUBLIC) is None
    p = {'not':{'op':'exists','left':{'probe':'x','path':['absent']}}}
    assert predicate(p,{'x':{}},CANDIDATES,PUBLIC) is None


def test_selector_is_candidate_grounded_and_ambiguous_rows_abstain():
    row = {'probe':'x','path':['items'],'where':{'field':'id','equals':{'candidate':'a1','path':['id']}},'select':['cost']}
    p = {'op':'lt','left':row,'right':{'value':20}}
    assert predicate(p,{'x':{'items':[{'id':'cheap','cost':10}]}},CANDIDATES,PUBLIC) is True
    assert predicate(p,{'x':{'items':[{'id':'cheap','cost':10},{'id':'cheap','cost':30}]}},CANDIDATES,PUBLIC) is None


@pytest.mark.parametrize('fault',['goal','candidate','operator','duplicate','nonfinite'])
def test_unregistered_or_unexecutable_test_plans_are_rejected(fault):
    p = plan()
    if fault=='goal': p['goal_quote']='fabricated secret reference answer'
    if fault=='candidate': p['support_a1']['right']={'value':'cheap'}
    if fault=='operator': p['support_a1']['op']='__import__'
    if fault=='duplicate': p['probes'][1]['id']='both'
    if fault=='nonfinite': p['support_a1']['right']={'value':float('inf')}
    with pytest.raises(ValueError): validate_plan(p,PUBLIC)


def test_targeted_probe_selection_can_save_reads_against_same_menu_full_scan():
    # OR support cannot be refuted until both terms are observed: one shared
    # read is insufficient here. Full scan also purchases the irrelevant query.
    p = validate_plan(plan(),PUBLIC)
    env = Reads(); state = env.snapshot()
    target = run_plan(p,env,state,PUBLIC,CANDIDATES,max_probes=3)
    env = Reads()
    full = run_plan(p,env,env.snapshot(),PUBLIC,CANDIDATES,policy='full_scan',max_probes=3)
    assert target['verdicts']=={'support_a0':False,'support_a1':True}
    assert full['verdicts']==target['verdicts']
    assert target['api_calls']==2 and full['api_calls']==3


def test_plan_registration_reaches_progress_before_first_probe():
    env = Reads(); events=[]
    ledger = Ledger(1,100000,progress=lambda e:events.append(copy.deepcopy(e)))
    def check_registration():
        assert any(e['status']=='contrast_plan_registered' for e in events)
        assert events[-1]['protocol_events'][0]['plan_hash']==digest(plan())
    env.on_read = check_registration
    result = acquire_plan(ScriptedModel([plan()]),ledger,env,env.snapshot(),PUBLIC,[],CANDIDATES,17)
    assert result['registration']['status']=='registered_before_probes'


def test_probe_budget_reserves_before_any_api_call():
    env = Reads(); env.tools.max_online_calls=0
    result = run_plan(validate_plan(plan(),PUBLIC),env,env.snapshot(),PUBLIC,CANDIDATES)
    assert result['probes']==[] and result['api_calls']==0
    assert all(v is None for v in result['verdicts'].values())


def test_failed_tools_consume_budget_but_offline_evaluation_is_reported_separately():
    tools = ToolLedger(1)
    def fail(): raise TimeoutError('read timed out')
    with pytest.raises(TimeoutError): tools.call({'read':1},fail)
    with pytest.raises(RuntimeError,match='tool_call_budget'): tools.call({'read':2},lambda:{})
    tools.call({'replay':1},lambda:{'ok':True},phase='evaluation')
    assert tools.summary()['online_calls']==1
    assert tools.summary()['evaluation_calls']==1
    assert tools.summary()['failed_calls']==1


def test_identical_candidates_skip_plan_generation_and_probes():
    env = Diagnostic('inventory',173)
    ledger = Ledger(2,100000)
    result = decide(ScriptedModel([{'op':'inspect'},{'op':'inspect'}]),env,[],'claim','cmt',1,ledger,'peer')
    assert result.status=='no_action_change' and ledger.summary()['calls']==2
    assert not ledger.protocol_events


def test_probe_that_changes_live_state_is_an_error():
    env = Reads()
    env.on_read=lambda:env.state.update(version=1)
    with pytest.raises(RuntimeError,match='probe_mutated_live_state'):
        run_plan(validate_plan(plan(),PUBLIC),env,env.snapshot(),PUBLIC,CANDIDATES)


def test_ungrounded_threshold_cannot_authorize_a_switch():
    p = plan()
    p['support_a1'] = {'all':[p['support_a1'],{'op':'lt','left':{'probe':'both','path':['price']},
                                            'right':{'value':982734}}]}
    with pytest.raises(ValueError,match='literal_not_grounded'):
        validate_plan(p,PUBLIC,candidates=CANDIDATES)


def diagnostic_pair():
    env = Diagnostic('inventory',173)
    env.rows[0].update(cost=100,available=True)
    env.rows[1].update(cost=1,available=True)
    env.step({'op':'inspect'},env.snapshot())
    a0 = {'op':'commit','id':env.rows[0]['id'],'version':0}
    a1 = {'op':'commit','id':env.rows[1]['id'],'version':0}
    def cost(candidate):
        return {'probe':'items','path':['items'],
                'where':{'field':'id','equals':{'candidate':candidate,'path':['id']}},'select':['cost']}
    p = {'goal_quote':env.contract['goal'],'probes':[{'id':'items','action':{'op':'inspect'}}],
         'support_a0':{'op':'lt','left':cost('a0'),'right':cost('a1')},
         'support_a1':{'op':'lt','left':cost('a1'),'right':cost('a0')}}
    return env,a0,a1,p


def test_contrast_can_distinguish_two_publicly_valid_actions_without_hidden_evaluation():
    env,a0,a1,p = diagnostic_pair()
    ledger = Ledger(3,100000)
    result = decide(ScriptedModel([a0,a1,p]),env,[],'candidate advice','cmt',17,ledger,'peer')
    assert all(branch['check']['valid'] for branch in result.branches)
    assert result.status=='contrast_supports_change' and result.action==a1
    assert len(result.evidence['probes'])==1
    assert all('reference_id' not in call['prompt'] for call in ledger.calls)


def test_no_message_candidate_pair_does_not_leak_the_donor_message_into_test_planning():
    env,a0,a1,p = diagnostic_pair()
    ledger = Ledger(3,100000)
    result = decide(ScriptedModel([a0,a1,p]),env,[],'SECRET_DONOR_HINT','cmt_self_pair',17,ledger,'peer')
    assert result.action==a1
    assert all('SECRET_DONOR_HINT' not in call['prompt'] for call in ledger.calls)


def test_row_quantifier_handles_partial_records_without_turning_unknown_into_pass():
    p = {'any_row':{'source':{'probe':'items','path':[]},'predicate':{
        'all':[{'op':'eq','left':{'item':True,'path':['available']},'right':{'value':True}},
               {'op':'lt','left':{'item':True,'path':['cost']},'right':{'value':10}}]}}}
    assert predicate(p,{'items':[{'available':True,'cost':3}]},{},PUBLIC) is True
    assert predicate(p,{'items':[{'available':True}]},{},PUBLIC) is None
    assert predicate(p,{'items':[]},{},PUBLIC) is False
    assert predicate(p,{'items':[{'available':True,'cost':3}]*129},{},PUBLIC) is None


def test_single_action_refutation_uses_the_same_public_probe_and_falls_back():
    env,a0,a1,p = diagnostic_pair()
    selected = {'probe':'items','path':['items'],
                'where':{'field':'id','equals':{'candidate':'a1','path':['id']}},'select':['cost']}
    refute = {'goal_quote':env.contract['goal'],'probes':p['probes'],
              'refute':{'any_row':{'source':{'probe':'items','path':['items']},'predicate':{
                  'all':[{'op':'eq','left':{'item':True,'path':['available']},'right':{'value':True}},
                         {'op':'lt','left':{'item':True,'path':['cost']},'right':selected}]}}}}
    ledger = Ledger(3,100000)
    # The pending action is the expensive candidate. A public cheaper row
    # refutes it; the no-message fallback is a separate charged model call.
    result = decide(ScriptedModel([a0,refute,a1]),env,[],'advice','single_refute',17,ledger,'peer')
    assert result.status=='single_action_refuted' and result.action==a1
    assert ledger.summary()['calls']==3
