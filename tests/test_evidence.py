import itertools
import pytest

from hiveflow.evidence import Atom, EvidenceModel, EvidencePlanner, Query


def ambiguous_models():
    queries = [Query('trace','provenance',1),Query('read','observation',2)]
    models = [EvidenceModel('shared',(
        Atom(0,.9,{'trace':'shared','read':'uninformative'}),
        Atom(1,.1,{'trace':'shared','read':'uninformative'}))),
        EvidenceModel('distinct',(
        Atom(0,.1,{'trace':'distinct','read':'uninformative'}),
        Atom(1,.9,{'trace':'distinct','read':'uninformative'})))]
    return models,queries


def test_resolve_ancestry_before_buying_uninformative_observation():
    models,queries = ambiguous_models()
    planner = EvidencePlanner(models,queries,max_depth=2)
    p = planner.plan(budget=2)
    assert p['action']=='query:trace'
    assert p['value']==pytest.approx(.11)
    after = planner.plan([('trace','shared')],budget=1)
    assert after['action']=='label_0' and after['decision_stable']
    assert after['excluded_models']==['distinct']
    assert after['model_probabilities']=={'shared':pytest.approx(.1)}


def test_new_observation_when_trace_does_not_resolve_anything():
    model = EvidenceModel('uninformative_lineage',tuple(
        Atom(t,.5,{'trace':'unknown','read':t}) for t in (0,1)))
    planner = EvidencePlanner([model],[Query('trace','provenance',1),Query('read','observation',1)])
    p = planner.plan(budget=1)
    assert p['action']=='query:read'
    assert p['value']==pytest.approx(.01)


def test_expensive_metadata_and_no_budget_do_not_force_a_query():
    models,queries = ambiguous_models()
    planner = EvidencePlanner(models,queries,cost_per_unit=.3)
    assert planner.plan(budget=4)['action']=='abstain'
    assert planner.plan(budget=0)['query_values']=={}
    assert planner.plan(budget=4,depth=0)['action']=='abstain'


def test_bayesian_model_mass_updates_with_observation_likelihood():
    models = [EvidenceModel('a',(Atom(0,.25,{'q':'rare'}),Atom(0,.75,{'q':'common'}))),
              EvidenceModel('b',(Atom(1,.75,{'q':'rare'}),Atom(1,.25,{'q':'common'})))]
    planner = EvidencePlanner(models,[Query('q','observation',1)])
    p = planner.plan([('q','rare')],budget=0,policy='bayesian')
    assert p['model_weights']=={'a':pytest.approx(.25),'b':pytest.approx(.75)}
    assert p['terminal_risks']['label_1']==pytest.approx(.25)


def test_rare_model_and_rare_observation_do_not_underflow_the_posterior():
    models=[EvidenceModel('likely',(Atom(0,1.,{'q':'ordinary'}),)),
            EvidenceModel('rare',(Atom(1,1e-200,{'q':'rare'}),Atom(0,1.-1e-200,{'q':'ordinary'})))]
    planner=EvidencePlanner(models,[Query('q','observation',1)],model_priors={'likely':1.,'rare':1e-200})
    p=planner.plan([('q','rare')],budget=0,policy='bayesian')
    assert p['model_weights']=={'rare':pytest.approx(1.)}
    assert p['action']=='label_1'


def test_joint_outcomes_preserve_copy_dependence():
    independent=[]
    shared=[]
    for t in (0,1):
        for first,second in itertools.product((0,1),repeat=2):
            probability=.5*(.75 if first==t else .25)*(.75 if second==t else .25)
            independent.append(Atom(t,probability,{'a':first,'b':second}))
        for result in (0,1):
            shared.append(Atom(t,.5*(.75 if result==t else .25),{'a':result,'b':result}))
    planner = EvidencePlanner([EvidenceModel('independent',tuple(independent)),
                               EvidenceModel('shared',tuple(shared))],
                              [Query('a','observation',1),Query('b','observation',1)])
    r = planner.plan([('a',1),('b',1)],budget=0)
    assert r['model_probabilities']=={'independent':pytest.approx(.9),'shared':pytest.approx(.75)}
    assert r['action']=='abstain'
    b = planner.plan([('a',1),('b',1)],budget=0,policy='bayesian')
    assert b['action']=='label_1' and b['decision_stable'] is False


def test_impossible_observation_is_retained_as_misspecification():
    models,queries = ambiguous_models()
    p=EvidencePlanner(models,queries).plan([('trace','not_in_pool')],budget=1)
    assert p['action']=='abstain'
    assert p['status']=='model_misspecification'
    assert p['posterior_interval'] is None and p['model_weights']=={}
    assert not p['decision_stable']


def test_planning_resource_limit_abstains_without_partial_best_action():
    models,queries = ambiguous_models()
    p=EvidencePlanner(models,queries,max_states=1).plan(budget=2)
    assert p['action']=='abstain' and p['status']=='planning_budget_exhausted'
    assert p['query_values']=={}


def test_public_inputs_copied_and_permutations_preserve_policy():
    models,queries = ambiguous_models()
    p=EvidencePlanner(models,queries)
    original=p.plan(budget=2)
    reverse=EvidencePlanner(list(reversed(models)),list(reversed(queries))).plan(budget=2)
    assert reverse['action']==original['action']
    assert reverse['value']==pytest.approx(original['value'])
    models[0].atoms[0].observations['trace']='mutated_after_registration'
    assert p.plan(budget=2)==original


def test_invalid_models_histories_and_limits_are_rejected():
    models,queries=ambiguous_models()
    with pytest.raises(ValueError): EvidencePlanner(models,[Query('bad','observation',0)])
    with pytest.raises(ValueError): EvidencePlanner(models,queries,model_priors={'shared':1})
    with pytest.raises(ValueError): EvidencePlanner(models,queries,max_depth=5)
    with pytest.raises(ValueError): EvidencePlanner([EvidenceModel('bad',(Atom(0,.4,{'q':1}),))],[Query('q','observation',1)])
    with pytest.raises(ValueError): EvidencePlanner([EvidenceModel('bad',(Atom(0,1.,{'q':float('nan')}),))],[Query('q','observation',1)])
    p=EvidencePlanner(models,queries)
    with pytest.raises(ValueError): p.plan([('trace','shared'),('trace','shared')],budget=2)
    with pytest.raises(ValueError): p.plan([('unknown',1)],budget=2)
    with pytest.raises(ValueError): p.plan(budget=True)


def test_stale_peer_proposal_cannot_spend_after_a_revision():
    from hiveflow.evidence_runtime import EvidenceBoard, EvidencePeer
    models,queries=ambiguous_models()
    board=EvidenceBoard(EvidencePlanner(models,queries),['a','b'],budget=2)
    a,b=EvidencePeer('a'),EvidencePeer('b')
    first,stale=a.propose(board),b.propose(board)
    assert first['decision']==stale['decision']
    board.apply(first,lambda q:'shared')
    with pytest.raises(RuntimeError,match='stale'):
        board.apply(stale,lambda q:pytest.fail('stale query executed'))
    assert board.spent==1 and len(board.tool_attempts)==1
    board.apply(b.propose(board),lambda q:pytest.fail('terminal called a tool'))
    assert board.final['action']=='label_0'


def test_tool_failures_consume_budget_and_remain_in_trace():
    from hiveflow.evidence_runtime import EvidenceBoard
    models,queries=ambiguous_models()
    board=EvidenceBoard(EvidencePlanner(models,queries),['a'],budget=2)
    def failure(query):
        raise OSError('diagnostic failure')
    board.apply(board.propose('a'),failure)
    trace=board.trace()
    assert trace['weighted_cost_units']==1 and trace['tool_attempt_count']==1
    assert trace['tool_attempts'][0]['status']=='failed'
    assert trace['final']['action']=='abstain' and trace['error']['type']=='OSError'
    assert trace['events'][-1]['kind']=='QUERY_FAILED'
    assert trace['history']==[]


def test_central_emulator_and_peers_have_identical_observable_policy():
    from hiveflow.evidence_runtime import evidence_episode
    models,queries=ambiguous_models()
    p=EvidencePlanner(models,queries)
    arms=[evidence_episode(p,lambda q:'distinct',budget=2,topology=t)
          for t in ('peer_pull','centralized_emulator')]
    for key in ('history','weighted_cost_units','tool_attempt_count','final','pool_hash'):
        assert arms[0][key]==arms[1][key]
    assert arms[0]['final']['action']=='label_1'
    assert [len(x['local_receipts']) for x in arms[0]['peers']]==[1,0,0]


def test_forged_proposal_and_unknown_peer_do_not_spend_budget():
    from hiveflow.evidence_runtime import EvidenceBoard
    models,queries=ambiguous_models()
    b=EvidenceBoard(EvidencePlanner(models,queries),['a'],budget=2)
    with pytest.raises(ValueError): b.propose('not_registered')
    p=b.propose('a');p['decision']['action']='label_1'
    with pytest.raises(ValueError,match='differs'):
        b.apply(p,lambda q:pytest.fail('forged query executed'))
    assert b.spent==0 and not b.events
