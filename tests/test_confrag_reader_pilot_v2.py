import pytest

from hiveflow.confrag_reader_pilot_v2 import card_schema, episode, validate_card
from hiveflow.model import ScriptedModel


CASE = {'case_id': 'fixture', 'question': 'Do you believe the sky is blue?',
        'websites': [{'index': i, 'content': 'The sky is blue. ' * 100}
                     for i in range(5)]}
CONFIG = {'retrieval': {'width': 1100, 'overlap': 100,
                        'per_site': 3, 'ranking': 'prose'},
          'budget': {'max_calls': 6, 'max_tokens': 100000}}
KEYED = {'sources': {'source_'+str(i): {'group': 1, 'answer': 'blue',
                                      'reason': 'the source says so'} for i in range(5)}}


def test_candidate_can_survive_none_support_without_becoming_proof():
    windows = [{'span_id': '0@0000'}]
    card = {'candidate_answer': 'blue', 'support': 'none',
            'span_id': '0@0000', 'reason': 'uncertain'}
    assert validate_card(card, windows) == card
    assert 'none' in card_schema(windows)['properties']['support']['enum']
    with pytest.raises(ValueError):
        validate_card({**card, 'support': 'direct', 'span_id': ''}, windows)


def test_v2_uses_same_final_format_and_windows():
    cards = [{'candidate_answer': 'blue', 'support': 'direct',
              'span_id': f'{i}@0000', 'reason': 'source says blue'}
             for i in range(5)]
    central = episode(ScriptedModel([KEYED]), CASE, 'central_keyed', 4, CONFIG)
    silo = episode(ScriptedModel(cards+[KEYED]), CASE, 'silo_keyed', 4, CONFIG)
    assert central['windows'] == silo['windows']
    assert central['final'] == silo['final']
    assert central['ledger']['calls'] == 1 and silo['ledger']['calls'] == 6
    assert not silo['card_errors']
