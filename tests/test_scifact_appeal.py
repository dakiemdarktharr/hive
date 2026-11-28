import json
from pathlib import Path

import pytest

from hiveflow.protocol import Reply
from hiveflow.scifact_appeal import (actor_ids, target_veto, validate_appeal,
                                     validate_response, run_replay_case)
from scripts.scifact_appeal_replay import public_pilot_rows


DOC = {'doc_id': '12', 'title': 'Trial', 'sentences': [
    {'id': 0, 'text': 'Intervention did not change survival.'},
    {'id': 1, 'text': 'The survival rate remained equal.'}]}


class View:
    claims = {'7': {'id': 7, 'claim': 'The intervention increases survival.'}}

    def document(self, doc_id):
        assert doc_id == '12'
        return DOC


class FakeModel:
    def __init__(self, replies):
        self.replies = iter(replies)
        self.prompts = []

    def reservation(self, prompt):
        return 100

    def generate(self, prompt, seed, json_schema=None):
        self.prompts.append((prompt, seed, json_schema))
        return Reply(next(self.replies), 100, 20, .1)


def base(veto='N'):
    packet = {'label': 'CONTRADICT', 'sentences': [0]}
    return {'claim_id': 7, 'method': 'peer_prune', 'seed': 197, 'error': None,
            'prediction': {} if veto == 'N' else {'12': packet},
            'before_pruning': {'12': packet},
            'pruning_review': {'reviewer': 'peer-1', 'verdict': {'12': veto}},
            'worker_reports': [{'peer': 'peer-0', 'doc_id': '12', 'evidence': packet}],
            'retrieved': [{'doc_id': '12'}],
            'ledger': {'calls': 2, 'input_tokens': 500, 'output_tokens': 30}}


def test_frozen_public_pilot_projection_has_no_gold_or_missing_branch():
    root = Path(__file__).resolve().parents[1]
    config = json.loads((root / 'configs/scifact-appeal-replay.json').read_text())
    rows = public_pilot_rows(root / 'evidence/native-pruning-pilot-2026-11-28/attempt1-numerical.zip', config)
    assert len(rows) == 64
    assert all('score' not in row and 'gold' not in row for row in rows.values())
    assert {method for _, method in rows} == {'direct_prune', 'peer_prune'}


def test_target_rule_and_peer_identity_are_public_and_deterministic():
    row = base()
    row['before_pruning']['21'] = {'label': 'CONTRADICT', 'sentences': [0]}
    row['pruning_review']['verdict']['21'] = 'N'
    assert target_veto(row) == '12'
    assert actor_ids(row, '12') == ('peer-0', 'peer-1')
    row['worker_reports'][0]['peer'] = 'peer-1'
    assert actor_ids(row, '12') == ('peer-2', 'peer-1')


@pytest.mark.parametrize('bad', [
    {'doc_id': '12', 'sentence_ids': [1], 'claim_facet': 'x',
     'contradiction_explanation': 'y', 'plausible_veto_reason': 'z'},
    {'doc_id': '12', 'sentence_ids': [0, 0], 'claim_facet': 'x',
     'contradiction_explanation': 'y', 'plausible_veto_reason': 'z'},
    {'doc_id': '13', 'sentence_ids': [0], 'claim_facet': 'x',
     'contradiction_explanation': 'y', 'plausible_veto_reason': 'z'},
])
def test_appeal_rejects_out_of_packet_duplicate_and_wrong_source(bad):
    with pytest.raises(ValueError):
        validate_appeal(json.dumps(bad), '12', [0])


def test_response_requires_cited_original_rationale_for_restoration():
    bad = {'doc_id': '12', 'decision': 'K', 'sentence_ids': [],
           'reason_code': 'explicit_refutation', 'explanation': 'yes'}
    with pytest.raises(ValueError):
        validate_response(json.dumps(bad), '12', [0])


def test_peer_appeal_restores_original_packet_and_charges_two_calls():
    appeal = {'doc_id': '12', 'sentence_ids': [0], 'claim_facet': 'survival',
              'contradiction_explanation': 'Source reports no increase.',
              'plausible_veto_reason': 'Small sample.'}
    response = {'doc_id': '12', 'decision': 'K', 'sentence_ids': [0],
                'reason_code': 'explicit_refutation', 'explanation': 'Explicit no increase.'}
    model = FakeModel([json.dumps(appeal), json.dumps(response)])
    row = run_replay_case(model, View(), base(), 'peer_typed', 197,
                          {'max_calls': 2, 'max_tokens': 12000})
    assert row['error'] is None
    assert row['prediction'] == row['initial_proposal']
    assert row['extra_ledger']['calls'] == 2
    assert row['appeal_actor'] != row['reviewer']
    assert all('source_hash' in prompt for prompt, _, _ in model.prompts)


def test_failed_appeal_preserves_veto_and_records_cost():
    model = FakeModel(['not JSON'])
    row = run_replay_case(model, View(), base(), 'peer_typed', 197,
                          {'max_calls': 2, 'max_tokens': 12000})
    assert row['prediction'] == {}
    assert row['error']['type'] == 'JSONDecodeError'
    assert row['extra_ledger']['calls'] == 1


def test_repeat_reviews_require_both_k_primary_and_either_k_secondary():
    model = FakeModel(['{"12":"K"}', '{"12":"N"}'])
    row = run_replay_case(model, View(), base(), 'repeat_review', 197,
                          {'max_calls': 2, 'max_tokens': 12000})
    assert row['prediction'] == {}
    assert row['prediction_any'] == row['initial_proposal']
    assert row['extra_ledger']['calls'] == 2


def test_inactive_record_keeps_zero_extra_cost():
    model = FakeModel([])
    row = run_replay_case(model, View(), base('K'), 'peer_typed', 197,
                          {'max_calls': 2, 'max_tokens': 12000})
    assert row['target_doc_id'] is None
    assert row['extra_ledger']['calls'] == 0
    assert row['prediction'] == row['initial_prediction']


def test_inactive_repeat_has_a_scoreable_secondary_prediction():
    row = run_replay_case(FakeModel([]), View(), base('K'), 'repeat_review', 197,
                          {'max_calls': 2, 'max_tokens': 12000})
    assert row['target_doc_id'] is None
    assert row['prediction_any'] == row['prediction'] == row['initial_prediction']
    assert row['extra_ledger']['calls'] == 0
