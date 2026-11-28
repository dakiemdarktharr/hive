from hiveflow.confrag_reader_pilot import ARMS, episode
from hiveflow.model import ScriptedModel


CASE = {'case_id': 'fixture', 'question': 'What color?',
        'websites': [{'index': i, 'content': 'The color is blue. ' * 100}
                     for i in range(5)]}
CONFIG = {'retrieval': {'width': 1100, 'overlap': 100,
                        'per_site': 3, 'ranking': 'prose'},
          'budget': {'max_calls': 6, 'max_tokens': 100000}}
KEYED = {'sources': {'source_'+str(i): {'group': 1, 'answer': 'blue',
                                      'reason': 'source says blue'} for i in range(5)}}


def test_readers_share_retrieval_and_final_contract():
    card = lambda i: {'answer': 'blue', 'reason': 'source says blue',
                      'span_id': f'{i}@0000', 'status': 'supported'}
    central = episode(ScriptedModel([KEYED]), CASE, ARMS[0], 3, CONFIG)
    silo = episode(ScriptedModel([card(i) for i in range(5)]+[KEYED]),
                   CASE, ARMS[1], 3, CONFIG)
    assert central['final'] == silo['final']
    assert central['windows'] == silo['windows']
    assert central['ledger']['calls'] == 1
    assert silo['ledger']['calls'] == 6
    assert not central['error'] and not silo['error']


def test_failed_source_reader_kept_in_denominator():
    silo = episode(ScriptedModel(['invalid']+[{'answer': '', 'reason': '',
        'span_id': '', 'status': 'unknown'} for _ in range(4)]+[KEYED]),
        CASE, ARMS[1], 3, CONFIG)
    assert silo['ledger']['calls'] == 6
    assert len(silo['card_errors']) == 1
    assert silo['cards'][0]['status'] == 'unknown'
