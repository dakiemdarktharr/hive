import pytest

from hiveflow.confrag_keyed import keyed_schema, materialize_keyed


CASE = {'websites': [{'index': i} for i in (1, 10, 15, 12, 11)]}


def test_fixed_source_keys_and_complete_partition():
    schema = keyed_schema(CASE)
    assert schema['properties']['sources']['required'] == [
        'source_1', 'source_10', 'source_15', 'source_12', 'source_11']
    raw = {'sources': {
        'source_1': {'group': 1, 'answer': 'A', 'reason': 'reason A'},
        'source_10': {'group': 2, 'answer': 'B', 'reason': 'reason B'},
        'source_15': {'group': 1, 'answer': 'A', 'reason': 'reason A'},
        'source_12': {'group': 2, 'answer': 'B', 'reason': 'reason B'},
        'source_11': {'group': 2, 'answer': 'B', 'reason': 'reason B'}}}
    result = materialize_keyed(raw, CASE)
    assert result['answers'] == [
        {'index': [1, 15], 'answer': 'A', 'reason': ['reason A']},
        {'index': [10, 12, 11], 'answer': 'B', 'reason': ['reason B']}]


def test_missing_key_rejected_and_empty_answer_explicit():
    raw = {'sources': {'source_'+str(i): {
        'group': 1, 'answer': '', 'reason': ''} for i in (1, 10, 15, 12, 11)}}
    result = materialize_keyed(raw, CASE)
    assert result['answers'] == [{'index': [1, 10, 15, 12, 11],
                                  'answer': 'Unknown', 'reason': []}]
    del raw['sources']['source_11']
    with pytest.raises(ValueError, match='cover'):
        materialize_keyed(raw, CASE)
