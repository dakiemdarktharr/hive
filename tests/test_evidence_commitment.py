import pytest

from hiveflow.evidence import EvidencePlanner
from hiveflow.evidence_commitment import FixedModelPlanner
from hiveflow.evidence_diagnostics import diagnostics
from hiveflow.evidence_runtime import evidence_episode


def fixture(name='uninformative_metadata'):
    return next(c for c in diagnostics() if c.name==name)


def test_persistent_model_policy_avoids_rectangularity_counterexample_and_commits():
    case=fixture()
    rectangular=EvidencePlanner(case.pool,case.queries,cost_per_unit=.1)
    assert rectangular.plan(budget=1)['action']=='abstain'
    fixed=FixedModelPlanner(case.pool,case.queries,budget=1,cost_per_unit=.1)
    root=fixed.plan(budget=1)
    assert root['action']=='query:read_a' and root['value']==pytest.approx(.2)
    after=fixed.plan([('read_a',1)],budget=0)
    assert after['action']=='label_1'
    assert after['committed_root_value']==pytest.approx(.2)
    assert after['value']==pytest.approx(4/13)
    assert after['decision_stable'] is False
    # Local replanning would abandon the root policy and abstain.
    assert rectangular.plan([('read_a',1)],budget=0)['action']=='abstain'
    for generator in case.generators:
        expected=0
        for atom in generator.atoms:
            action=fixed.plan([('read_a',atom.observations['read_a'])],budget=0)['action']
            expected+=atom.probability*(float(int(action[-1])!=atom.truth)+.1)
        assert expected==pytest.approx(.2)


def test_fixed_model_commitment_preserves_equal_peer_and_emulator_decisions():
    case=fixture()
    traces=[]
    for topology in ('peer_pull','centralized_emulator'):
        planner=FixedModelPlanner(case.pool,case.queries,budget=1,cost_per_unit=.1)
        traces.append(evidence_episode(planner,lambda q:1,budget=1,policy='fixed_model',topology=topology))
    for key in ('history','final','weighted_cost_units','tool_attempt_count'):
        assert traces[0][key]==traces[1][key]
    assert traces[0]['final']['action']=='label_1'
    assert traces[0]['weighted_cost_units']==1


def test_fixed_model_limits_abort_and_do_not_publish_a_partial_policy():
    case=fixture()
    for limits in ({'max_frontier':1},{'max_candidates':1},{'max_states':1}):
        planner=FixedModelPlanner(case.pool,case.queries,budget=3,cost_per_unit=.01,**limits)
        plan=planner.plan(budget=3)
        assert plan['action']=='abstain' and plan['status']=='planning_budget_exhausted'
        assert plan['committed_policy']['action']=='abstain'
        assert 'limit_reason' in plan


def test_fixed_model_rejects_history_and_budget_rebasing_but_retains_off_support():
    case=fixture('ordinary')
    planner=FixedModelPlanner(case.pool,case.queries,budget=1,cost_per_unit=.01)
    with pytest.raises(ValueError,match='budget inconsistent'):
        planner.plan([('read_a',1)],budget=1)
    with pytest.raises(ValueError,match='committed query'):
        planner.plan([('trace','unknown')],budget=0)
    actual=planner.plan([('read_a',2)],budget=0)
    assert actual['action']=='abstain' and actual['status']=='model_misspecification'
    assert actual['committed_policy'] is None
