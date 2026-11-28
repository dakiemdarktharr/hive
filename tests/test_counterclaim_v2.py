"""Source-window and shared output contracts for the Colab repair diagnostic."""

import hashlib

import pytest

from hiveflow.counterclaim import local_sources, receiver
from hiveflow.counterclaim_v2 import (
    answer_guidance, source_windows, validate_answer_v2, validate_warrant_v2,
    warrant_schema_v2,
)
from hiveflow.model import ScriptedModel
from scripts.counterclaim_pilot import episode


def _case(question='What is the answer?'):
    texts = ['The answer is Alpha.', 'The answer is Beta.', 'A third text says Alpha.']
    return {'case_id': 'fixture-v2', 'question': question, 'peer_count': 3,
            'documents': [{'doc_id': f'd{i:02d}', 'holder': f'peer-{i}',
                           'root': hashlib.sha256(t.encode()).hexdigest(), 'text': t}
                          for i, t in enumerate(texts)]}


def test_source_window_receipt_is_original_bytes_not_model_copied_text():
    case = _case()
    local = local_sources(case, 'peer-1')
    window = source_windows(local)[0]
    assert window['quote'] == local[0]['text'][window['start']:window['end']]
    assert window['span_id'] in warrant_schema_v2(local)['properties']['span_id']['enum']
    response = {'answers': ['Beta'], 'span_id': window['span_id'], 'stance': 'counter'}
    receipt = validate_warrant_v2(case, 'peer-1', response)
    assert receipt['quote'] == local[0]['text']
    assert receipt['root'] == local[0]['root']
    with pytest.raises(ValueError, match='unavailable'):
        validate_warrant_v2(case, 'peer-0', response)
    with pytest.raises(ValueError, match='none requires'):
        validate_warrant_v2(case, 'peer-1', {**response, 'stance': 'none'})


def test_overlapping_windows_still_reconstruct_exact_contiguous_bytes():
    text = 'A' * 400
    source = {'source_id': 'd00', 'holder': 'peer-0', 'root': hashlib.sha256(text.encode()).hexdigest(),
              'text': text}
    windows = source_windows([source], width=100, overlap=20)
    assert len(windows) == 5
    assert len({w['span_id'] for w in windows}) == len(windows)
    assert all(text[w['start']:w['end']] == w['quote'] for w in windows)


def test_yes_no_and_duplicate_citations_are_shared_contract_repairs():
    case = _case('Is the answer Alpha?')
    assert 'yes/no' in answer_guidance(case)
    response = {'answers': ['True', 'False'], 'citations': ['d00', 'd00'],
                'resolution': 'multiple'}
    checked = validate_answer_v2(case, 'peer-0', response)
    assert checked == {'answers': ['yes', 'no'], 'citations': ['d00'],
                       'resolution': 'multiple'}
    assert response['citations'] == ['d00', 'd00']


def test_span_id_episode_can_change_receiver_answer():
    case = _case()
    holder = receiver(case)
    own = local_sources(case, holder)[0]
    first = {'answers': ['Alpha'], 'citations': [own['source_id']], 'resolution': 'single'}
    replies = [first]
    donors = [f'peer-{j}' for j in range(3) if f'peer-{j}' != holder]
    for donor in donors:
        span = source_windows(local_sources(case, donor))[0]
        replies.append({'answers': ['Beta'], 'span_id': span['span_id'],
                        'stance': 'counter'})
    selected_donor = donors[0]
    selected_id = local_sources(case, selected_donor)[0]['source_id']
    replies.append({'answers': ['Beta'], 'citations': [selected_id],
                    'resolution': 'single'})
    config = {'stage': 'development_span_id_repair',
              'budget': {'max_calls': 5, 'max_tokens': 30000},
              'message_byte_budget': 800, 'max_warrants': 2}
    row = episode(ScriptedModel(replies), case, 'flat', 13, config)
    assert row['protocol_version'] == 'span_id_repair'
    assert row['error'] is None
    assert row['final']['answers'] == ['Beta']
    assert len(row['selected']) == 2
    assert row['ledger']['calls'] == 4
