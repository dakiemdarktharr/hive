"""Contracts for the development-only prospective challenge candidate."""

import hashlib
from pathlib import Path
import subprocess
import sys

import pytest

from hiveflow.counterclaim import local_sources, receiver
from hiveflow.counterclaim_v2 import source_windows
from hiveflow.counterclaim_v3 import (
    answer_schema_v3, donor_order, enforce_protection, probe_prompt,
    revision_gate, select_pair, validate_answer_v3, validate_warrant_v3,
)
from hiveflow.model import ScriptedModel
from scripts.counterclaim_v3_pilot import episode, score


def _case(question='What is the answer?'):
    texts = ['The answer is Alpha.', 'The answer is Beta.',
             'An independent source says Alpha.', 'Another source says Beta.']
    return {'case_id': 'v3-fixture', 'question': question, 'peer_count': 4,
            'documents': [{'doc_id': f'd{i:02d}', 'holder': f'peer-{i}',
                           'root': hashlib.sha256(t.encode()).hexdigest(), 'text': t}
                          for i, t in enumerate(texts)]}


def _warrant(case, holder, answer):
    window = source_windows(local_sources(case, holder))[0]
    return validate_warrant_v3(case, holder, {'answers': [answer],
        'span_id': window['span_id'], 'stance': 'counter'})


def test_source_conflict_is_typed_and_independent_of_answer_count():
    case = _case()
    holder = receiver(case)
    own = local_sources(case, holder)[0]['source_id']
    schema = answer_schema_v3(case, [own])
    assert schema['properties']['source_conflict'] == {'type': 'boolean'}
    assert 'resolution' not in schema['properties']
    checked = validate_answer_v3(case, holder, {'answers': ['Alpha', 'Beta'],
        'citations': [own, own], 'source_conflict': False})
    assert checked['source_conflict'] is False and checked['citations'] == [own]
    with pytest.raises(ValueError, match='flag'):
        validate_answer_v3(case, holder, {**checked, 'source_conflict': 'false'})
    with pytest.raises(ValueError, match='empty'):
        validate_answer_v3(case, holder, {**checked, 'answers': ['[]']})


def test_two_root_gate_and_protection_keep_initially_cited_alternative():
    case = _case()
    holder = receiver(case)
    own = local_sources(case, holder)[0]['source_id']
    initial = {'answers': ['Alpha'], 'citations': [own], 'source_conflict': False}
    peers = donor_order(case, holder)
    first = _warrant(case, peers[0], 'Beta')
    second = _warrant(case, peers[1], 'Alpha')
    assert not revision_gate(initial, [first])['revise']
    assert revision_gate(initial, [first, second])['revise']
    assert not revision_gate(initial, [second])['revise']
    selected, receipt = select_pair([first, second], byte_budget=800)
    assert len(selected) == 2 and receipt['quote_bytes'] > 0
    assert select_pair([first], byte_budget=800, limit=0)[0] == []
    revised = {'answers': ['Beta'], 'citations': [first['source_id']],
               'source_conflict': False}
    final, protected = enforce_protection(initial, revised, selected)
    assert final['answers'] == ['Beta', 'Alpha']
    assert len(protected) == 1 and own in final['citations']
    assert revised['answers'] == ['Beta']


def test_adaptive_prompt_discloses_first_warrant_only_to_second_peer():
    case = _case()
    holder = receiver(case)
    peers = donor_order(case, holder)
    initial = {'answers': ['Alpha'], 'citations': [], 'source_conflict': False}
    first = _warrant(case, peers[0], 'Beta')
    parallel = probe_prompt(case, peers[1], initial, {'falsifier': 'Beta evidence'})
    adaptive = probe_prompt(case, peers[1], initial, {'falsifier': 'Beta evidence'}, first)
    assert first['span_id'] not in parallel
    assert first['span_id'] in adaptive
    assert 'your_private_source_windows' in parallel
    assert 'your_private_source_windows' in adaptive


def test_episode_retains_raw_revision_and_gate_action():
    case = _case()
    holder = receiver(case)
    own = local_sources(case, holder)[0]['source_id']
    peers = donor_order(case, holder)
    windows = [source_windows(local_sources(case, peer))[0] for peer in peers[:2]]
    replies = [
        {'answers': ['Alpha'], 'citations': [own], 'source_conflict': False},
        {'falsifier': 'A source asserts Beta'},
        {'answers': ['Beta'], 'span_id': windows[0]['span_id'], 'stance': 'counter'},
        {'answers': ['Alpha'], 'span_id': windows[1]['span_id'], 'stance': 'support'},
        {'answers': ['Beta'], 'citations': [windows[0]['source_id']],
         'source_conflict': False},
    ]
    config = {'budget': {'max_calls': 5, 'max_tokens': 50000},
              'message_byte_budget': 800, 'max_warrants': 2}
    row = episode(ScriptedModel(replies), case, 'adaptive_gate', 11, config)
    assert row['error'] is None and row['gate']['revise']
    assert row['raw_revision']['answers'] == ['Beta']
    assert row['final']['answers'] == ['Beta', 'Alpha']
    assert row['ledger']['calls'] == 5 and len(row['protection']) == 1


def test_ramdocs_answer_count_is_not_scored_as_source_conflict():
    row = {'final': {'answers': ['Alpha', 'Beta'], 'citations': [],
                     'source_conflict': True}}
    result = score(row, {'gold_answers': ['Alpha', 'Beta'],
                         'wrong_answers': []}, 'ramdocs')
    assert result['set_exact'] == 1
    assert result['source_conflict_gold'] is None
    assert result['source_conflict_correct'] is None
    contra = score(row, {'answers': [{'answer': 'Alpha'}, {'answer': 'Beta'}],
                         'conflicting_answer_pairs': []}, 'contraqa')
    assert contra['set_exact'] == 1 and contra['source_conflict_correct'] == 0


def test_colab_entry_points_import_when_invoked_as_scripts():
    root = Path(__file__).resolve().parents[1]
    for name in ('counterclaim_v3_pilot.py', 'counterclaim_v3_score_audit.py'):
        result = subprocess.run([sys.executable, str(root/'scripts'/name), '--help'],
                                cwd=root, capture_output=True, text=True)
        assert result.returncode == 0, result.stderr
