import pytest

from hiveflow.confrag_baseline import (card_schema, episode, final_schema,
                                       validate_card, validate_final)
from hiveflow.model import ScriptedModel


CASE = {'case_id': 'fixture', 'question': 'Where is the capital?',
        'websites': [{'index': i, 'content': 'The capital is Arcadia. ' * 10}
                     for i in range(5)]}
CONFIG = {'retrieval': {'width': 720, 'overlap': 80, 'per_site': 2},
          'budget': {'max_calls': 6, 'max_tokens': 100000}}


def test_final_requires_complete_nonduplicate_partition():
    good = {'answers': [{'answer': 'Arcadia', 'reason': 'each source says so',
                         'index': list(range(5))}]}
    assert validate_final(good, CASE)['answers'][0]['reason'] == ['each source says so']
    with pytest.raises(ValueError):
        validate_final({'answers': [{**good['answers'][0], 'index': [0, 0, 1, 2, 3]}]}, CASE)
    assert final_schema(CASE)['properties']['answers']['maxItems'] == 5


def test_card_requires_a_real_original_window():
    windows = [{'span_id': '0@0000'}]
    assert validate_card({'answer': 'Arcadia', 'reason': 'source', 'span_id': '0@0000',
                          'status': 'supported'}, windows)['answer'] == 'Arcadia'
    with pytest.raises(ValueError):
        validate_card({'answer': 'Arcadia', 'reason': '', 'span_id': 'wrong',
                       'status': 'supported'}, windows)
    assert '0@0000' in card_schema(windows)['properties']['span_id']['enum']


def test_scripted_diagnostic_uses_same_final_contract_for_both_arms():
    final = {'answers': [{'answer': 'Arcadia', 'reason': 'five sites agree',
                          'index': list(range(5))}]}
    central = episode(ScriptedModel([final]), CASE, 'central_single', 3, CONFIG)
    card = {'answer': 'Arcadia', 'reason': 'source', 'span_id': '0@0000',
            'status': 'supported'}
    replies = [{**card, 'span_id': f'{i}@0000'} for i in range(5)] + [final]
    mapped = episode(ScriptedModel(replies), CASE, 'source_mapreduce', 3, CONFIG)
    assert central['final'] == mapped['final']
    assert central['ledger']['calls'] == 1 and mapped['ledger']['calls'] == 6
    assert not central['error'] and not mapped['error']
