import pytest
from hiveflow.graph import Graph
from hiveflow.model import ScriptedModel
from hiveflow.runtime import episode
from hiveflow.tasks import Diagnostic
from hiveflow.scheduler import PeerPull, CentralizedHA


@pytest.mark.parametrize('scheduler',[PeerPull(),CentralizedHA()])
def test_handoff_uses_the_previous_peers_observed_history_and_preserves_recipient_privacy(tmp_path,scheduler):
    env = Diagnostic('inventory',173)
    row = min((r for r in env.rows if r['available']),key=lambda r:(r['cost'],r['id']))
    commit = {'op':'commit','id':row['id'],'version':row['version']}
    model = ScriptedModel(['no observations',{'op':'inspect'},'observed list',commit])
    graph = Graph(tmp_path/'private.sqlite')
    result = episode(model,env,'blind_share',173,graph,max_calls=4,max_steps=2,max_tokens=100000,
                     scheduler=scheduler,memory_policy='peer_local')
    assert result['evaluation']['success']
    first,second = result['decisions']
    assert second['history_before']==[]
    assert second['donor']==first['recipient']
    assert len(second['donor_history_before'])==1
    assert 'items' in second['donor_history_before'][0]['observation']
    assert all('items' not in h['observation'] for h in result['peer_memories'][second['recipient']])
    assert 'state' not in graph.get('goal-173:step-0:evidence')['payload']
    assert 'receipt' not in graph.get('goal-173:step-0:evidence')['payload']


def test_shared_history_remains_a_capable_information_control(tmp_path):
    env = Diagnostic('inventory',173)
    row = min((r for r in env.rows if r['available']),key=lambda r:(r['cost'],r['id']))
    model = ScriptedModel(['no observations',{'op':'inspect'},'observed list',
                           {'op':'commit','id':row['id'],'version':0}])
    result = episode(model,env,'blind_share',173,Graph(tmp_path/'shared.sqlite'),
                     max_calls=4,max_steps=2,max_tokens=100000,memory_policy='shared_history')
    assert 'items' in result['decisions'][1]['history_before'][0]['observation']


def test_single_agent_keeps_its_observations_and_has_no_forced_handoff(tmp_path):
    env = Diagnostic('inventory',173)
    row = min((r for r in env.rows if r['available']),key=lambda r:(r['cost'],r['id']))
    model = ScriptedModel([{'op':'inspect'},{'op':'commit','id':row['id'],'version':0}])
    result = episode(model,env,'single_agent',173,Graph(tmp_path/'single.sqlite'),
                     max_calls=2,max_steps=2,max_tokens=100000,memory_policy='peer_local')
    assert result['evaluation']['success'] and result['ledger']['calls']==2
    assert len(result['peer_memories'])==1


def test_exhausted_tool_budget_stops_before_another_model_call(tmp_path):
    env = Diagnostic('inventory',173)
    model = ScriptedModel([{'op':'inspect'}])
    result = episode(model,env,'single_agent',173,Graph(tmp_path/'budget.sqlite'),
                     max_steps=2,max_tokens=100000,max_tool_calls=2)
    assert result['error']['message']=='tool_call_budget_exhausted_before_model'
    assert result['ledger']['calls']==1 and result['tool_ledger']['online_calls']==2
