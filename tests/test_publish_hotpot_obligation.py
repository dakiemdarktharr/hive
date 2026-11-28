"""The public projection must not copy model or benchmark text."""

import json

import pytest

from scripts.publish_hotpot_obligation import NUMERIC_SCORE, project, _safe_tree


def test_projection_allowlists_numbers_and_drops_private_text():
    row = {'run_id': '000-abc', 'case_id': 'task-one', 'arm': 'peer_obligation',
           'status': 'unchanged_answer', 'error': None,
           'score': {key: 0.5 for key in NUMERIC_SCORE},
           'ledger': {'calls': 2, 'attempted_calls': 2, 'input_tokens': 120,
                      'output_tokens': 30, 'inference_seconds': 1.2,
                      'cost_incomplete': False},
           'selected': [{'title': 'private title'}],
           'witnesses': [{'text': 'private paragraph'}], 'rejected': [],
           'calls': [{'prompt': 'private source content'}],
           'final': {'answer': 'private model text'}}
    public = project(row)
    blob = json.dumps(public)
    assert 'private' not in blob
    assert public['ledger']['cost_incomplete'] is False
    assert public['admitted_witness_count'] == 1


def test_guard_rejects_unexpected_prompt_field():
    with pytest.raises(ValueError, match='private field'):
        _safe_tree({'prompt': 'source text'})
