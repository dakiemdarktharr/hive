"""Contracts for exact provenance and a fixed-menu selector, run on Colab."""

import hashlib
import json

import pytest

from hiveflow.counterclaim import (
    answer_schema, local_sources, parse_exact, receiver, select_warrants,
    sources, validate_answer, validate_warrant,
)
from hiveflow.model import ScriptedModel
from scripts.counterclaim_pilot import episode, score


def _case():
    texts = ['The answer is Alpha.', 'The answer is Beta.', 'A third text says Alpha.']
    return {'case_id': 'fixture-1', 'question': 'What is the answer?', 'peer_count': 3,
            'documents': [{'doc_id': f'd{i:02d}', 'holder': f'peer-{i}',
                           'root': hashlib.sha256(t.encode()).hexdigest(), 'text': t}
                          for i, t in enumerate(texts)]}


def test_peer_receipts_bind_to_exact_source_and_holder():
    case = _case()
    assert receiver(case) in {s['holder'] for s in sources(case)}
    holder = 'peer-1'
    good = {'answers': ['Beta'], 'source_id': 'd01', 'quote': 'answer is Beta',
            'stance': 'counter'}
    receipt = validate_warrant(case, holder, good)
    assert receipt['root'] == case['documents'][1]['root']
    assert case['documents'][1]['text'][receipt['start']:receipt['end']] == good['quote']
    with pytest.raises(ValueError, match='source span'):
        validate_warrant(case, holder, {**good, 'quote': 'answer is Gamma'})
    with pytest.raises(ValueError, match='unowned source'):
        validate_warrant(case, 'peer-0', good)


def test_selector_prefers_divergence_under_shared_byte_cap():
    case = _case()
    initial = {'answers': ['Alpha'], 'citations': ['d00'], 'resolution': 'single'}
    beta = validate_warrant(case, 'peer-1', {'answers': ['Beta'], 'source_id': 'd01',
                                             'quote': 'answer is Beta', 'stance': 'counter'})
    alpha = validate_warrant(case, 'peer-2', {'answers': ['Alpha'], 'source_id': 'd02',
                                              'quote': 'says Alpha', 'stance': 'support'})
    chosen, record = select_warrants(initial, [alpha, beta], byte_budget=100,
                                     limit=1, policy='contrast')
    assert chosen == [beta]
    assert record['quote_bytes'] == len(beta['quote'].encode())
    assert select_warrants(initial, [alpha, beta], byte_budget=0, limit=1)[0] == []
    assert select_warrants(initial, [alpha, beta], byte_budget=100, limit=0)[0] == []


def test_receiver_cannot_cite_unseen_peer_source():
    case = _case()
    holder = receiver(case)
    forbidden = next(s['source_id'] for s in sources(case) if s['holder'] != holder)
    assert forbidden not in answer_schema(case, [s['source_id'] for s in local_sources(case, holder)])[
        'properties']['citations']['items']['enum']
    with pytest.raises(ValueError, match='citation unavailable'):
        validate_answer(case, holder, {'answers': ['Alpha'], 'citations': [forbidden],
                                        'resolution': 'single'})


def test_duplicate_json_key_rejected():
    with pytest.raises(ValueError, match='duplicate'):
        parse_exact('{"answers": [], "answers": []}', ('answers',))


def test_episode_keeps_invalid_peer_span_as_rejection():
    case = _case()
    holder = receiver(case)
    own = local_sources(case, holder)[0]
    initial = {'answers': ['Alpha'], 'citations': [own['source_id']], 'resolution': 'single'}
    replies = [initial]
    for donor in [f'peer-{j}' for j in range(3) if f'peer-{j}' != holder]:
        source = local_sources(case, donor)[0]
        replies.append({'answers': ['Beta'], 'source_id': source['source_id'],
                        'quote': 'invented quote', 'stance': 'counter'})
    config = {'budget': {'max_calls': 5, 'max_tokens': 30000},
              'message_byte_budget': 100, 'max_warrants': 1}
    row = episode(ScriptedModel(replies), case, 'contrast', 13, config)
    assert row['status'] == 'no_admitted_warrant'
    assert len(row['rejected']) == 2
    assert row['final'] == initial
    assert row['ledger']['calls'] == 3


def test_set_scorer_distinguishes_misinfo_and_ordinary():
    row = {'final': {'answers': ['Alpha'], 'citations': [], 'resolution': 'single'}}
    result = score(row, {'gold_answers': ['Alpha'], 'wrong_answers': ['Beta']}, 'ramdocs')
    assert result['set_exact'] == 1 and result['misinfo_present']
    row['final']['answers'] = ['Beta']
    assert score(row, {'gold_answers': ['Alpha'], 'wrong_answers': ['Beta']}, 'ramdocs')[
        'unsupported_or_misinfo_count'] == 1
    ordinary = score({'final': {'answers': ['Yes'], 'citations': [], 'resolution': 'single'}},
                     {'answers': [{'answer': True, 'evidence_ids': [0]}],
                      'conflicting_answer_pairs': []}, 'contraqa')
    assert ordinary['set_exact'] == 1 and ordinary['conflict_detection_correct'] == 1
