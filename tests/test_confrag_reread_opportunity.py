"""Boundary checks for the development-only literal reread diagnostic."""

import json

import pytest

from scripts.confrag_reread_opportunity import analyze_case


def test_full_source_keyword_outside_initial_windows_is_numeric_only():
    text = 'anchor ' * 900 + 'spacer ' * 400 + 'hiddenanswer'
    public = {'case_id': 'dev-fixture', 'question': 'anchor',
              'websites': [{'index': 3, 'content': text}]}
    gold = {'case_id': 'dev-fixture', 'contradicts': False,
            'answers': [{'index': [3],
                         'answer_judge_keyword': ['hiddenanswer']}]}
    row = analyze_case(public, gold)
    assert row['sites'][0]['any_full_hit']
    assert not row['sites'][0]['any_visible_hit']
    assert row['sites'][0]['full_only_site']
    assert 'hiddenanswer' not in json.dumps(row)


def test_gold_partition_mismatch_is_rejected():
    public = {'case_id': 'dev-fixture', 'question': 'anchor',
              'websites': [{'index': 3, 'content': 'anchor'}]}
    gold = {'case_id': 'dev-fixture', 'contradicts': False,
            'answers': [{'index': [4], 'answer_judge_keyword': ['anchor']}]}
    with pytest.raises(ValueError, match='missing from gold partition'):
        analyze_case(public, gold)
