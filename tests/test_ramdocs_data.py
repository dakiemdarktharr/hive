"""Data-boundary checks; executed on Colab by the hosted contract runner."""

import pytest

from hiveflow.ramdocs_data import partition_row, split_indices


def _row():
    return {'question': 'Who won?', 'documents': [
        {'text': 'A report names Ada.', 'type': 'correct', 'answer': 'Ada'},
        {'text': 'A false report names Bob.', 'type': 'misinfo', 'answer': 'Bob'}],
            'gold_answers': ['Ada'], 'wrong_answers': ['Bob'],
            'disambig_entity': ['Ada entity']}


def test_policy_projection_excludes_all_oracle_annotations():
    public, gold = partition_row(_row(), 17, 4)
    assert set(public) == {'case_id', 'question', 'peer_count', 'documents'}
    assert all(set(doc) == {'doc_id', 'holder', 'root', 'text'} for doc in public['documents'])
    assert gold['gold_answers'] == ['Ada']
    assert gold['document_annotations'][1]['type'] == 'misinfo'
    assert sorted({doc['holder'] for doc in public['documents']}) == ['peer-0', 'peer-1']


def test_split_is_reproducible_disjoint_and_complete():
    first = split_indices(500, 200, 'hiveflow-ramdocs-v1')
    second = split_indices(500, 200, 'hiveflow-ramdocs-v1')
    assert first == second
    assert len(first['development']) == 200
    assert len(first['confirmation']) == 300
    assert set(first['development']).isdisjoint(first['confirmation'])
    assert sorted(first['development'] + first['confirmation']) == list(range(500))


@pytest.mark.parametrize('bad', [None, [], {}, {'text': ''}])
def test_bad_document_is_not_silently_dropped(bad):
    raw = _row()
    raw['documents'][0] = bad
    with pytest.raises(ValueError):
        partition_row(raw, 0, 4)
