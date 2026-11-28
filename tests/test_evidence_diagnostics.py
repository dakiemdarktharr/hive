import pytest

from hiveflow.evidence_diagnostics import diagnostics, simulate, terminal_loss, weighted_summary


def test_silent_misspecification_exposes_false_stability_instead_of_claiming_safety():
    case=next(c for c in diagnostics() if c.name=='silent_misspecification')
    rows=[]
    for atom in case.generators[0].atoms:
        trace=simulate(case,atom,'robust',budget=1,cost_per_unit=.01,abstain_loss=.25,seed=1)
        loss=terminal_loss(trace['final']['action'],atom.truth,.25)
        rows.append({'probability':atom.probability,'trace':trace,'terminal_loss':loss,
                     'total_loss':loss+.01*trace['weighted_cost_units']})
    summary=weighted_summary(rows,.25,.01)
    assert summary['stable_wrong_probability']==pytest.approx(.95)
    assert summary['expected_total_loss']==pytest.approx(.96)
    assert summary['misspecification_probability']==0


def test_support_misspecification_and_failed_queries_have_distinct_accounting():
    cases={c.name:c for c in diagnostics()}
    unsupported=simulate(cases['off_support'],cases['off_support'].generators[0].atoms[0],
                         'robust',budget=1,cost_per_unit=.01,abstain_loss=.25,seed=1)
    failed=simulate(cases['tool_failure'],cases['tool_failure'].generators[0].atoms[0],
                    'robust',budget=1,cost_per_unit=.01,abstain_loss=.25,seed=1)
    assert unsupported['final']['status']=='model_misspecification'
    assert failed['final']['status']=='tool_failure'
    for trace in (unsupported,failed):
        assert trace['weighted_cost_units']==1 and trace['tool_attempt_count']==1
        assert trace['final']['action']=='abstain'
    assert unsupported['history']==[('read_a',2)]
    assert failed['history']==[]


def test_diagnostic_summaries_reject_partial_generating_distributions():
    with pytest.raises(ValueError,match='full generating distribution'):
        weighted_summary([{'probability':.5}],.25,.01)
