import pytest

from hiveflow.model import ScriptedModel
from hiveflow.protocol import Ledger
from hiveflow.scifact_pruning import parse_verdict, prune_evidence


DOCUMENTS = [{'doc_id': '11', 'sentences': [{'id': 0, 'text': 'A.'}]},
             {'doc_id': '15', 'sentences': [{'id': 0, 'text': 'B.'}]}]
PREDICTION = {'11': {'label': 'SUPPORT', 'sentences': [0]},
              '15': {'label': 'CONTRADICT', 'sentences': [0]}}


def test_pruning_only_drops_existing_evidence_and_records_charged_review():
    ledger = Ledger(4, 24000)
    kept, record = prune_evidence(ScriptedModel([{'11': 'K', '15': 'N'}]), 'Public claim.',
                                  DOCUMENTS, PREDICTION, 197, ledger, 'peer-2')
    assert kept == {'11': PREDICTION['11']}
    assert record['reviewer'] == 'peer-2' and not record['truth_or_independence_guarantee']
    assert ledger.summary()['calls'] == 1
    assert PREDICTION['15']['label'] == 'CONTRADICT'
    assert 'Read the full abstract' in ledger.calls[0]['prompt']


def test_pruning_rejects_duplicate_unknown_missing_and_nonverdict_outputs():
    for text in ('{"11":"K"}', '{"11":"K","15":"N","16":"K"}',
                 '{"11":"K","11":"N","15":"N"}', '{"11":"K","15":"SUPPORT"}'):
        with pytest.raises(ValueError):
            parse_verdict(text, PREDICTION)


def test_empty_proposal_skips_only_review_and_repair_cannot_bypass_budget():
    ledger = Ledger(1, 24000)
    assert prune_evidence(ScriptedModel([]), 'Public claim.', DOCUMENTS, {}, 197, ledger, 'peer-0') == ({}, {})
    assert ledger.summary()['calls'] == 0 and len(ledger.protocol_events) == 1
    with pytest.raises(RuntimeError, match='model_call_budget_exhausted'):
        prune_evidence(ScriptedModel([{'11': 'K'}]), 'Public claim.', DOCUMENTS,
                       PREDICTION, 197, ledger, 'peer-0')
    assert ledger.summary()['calls'] == 1 and not ledger.summary()['cost_incomplete']
    assert ledger.protocol_events[-1]['kind'] == 'schema_repair'


def test_wrong_model_review_is_not_reinterpreted_as_semantic_truth():
    ledger = Ledger(2, 24000)
    kept, record = prune_evidence(ScriptedModel([{}, {'11': 'N', '15': 'K'}]), 'Public claim.',
                                  DOCUMENTS, PREDICTION, 197, ledger, 'peer-1')
    assert kept == {'15': PREDICTION['15']}
    assert ledger.summary()['calls'] == 2 and len(ledger.protocol_events) == 1
    assert record['truth_or_independence_guarantee'] is False
