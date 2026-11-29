"""Boundary checks for the blinded ConfRAG development audit pack."""

from collections import Counter

from scripts.confrag_semantic_audit_pack import _entry, select_cases


def test_frozen_sample_balances_cells_regardless_of_input_order():
    rows = [{'case_id': f'case-{i:03d}',
             'stratum': 'conflict' if i < 100 else 'ordinary',
             'any_full_only_site': i % 2 == 0,
             'sites': [{'source_index': 0, 'full_only_site': i % 2 == 0,
                        'any_full_hit': True}]}
            for i in range(200)]
    first = select_cases(rows)
    second = select_cases(list(reversed(rows)))
    assert [row['case_id'] for row in first] == [row['case_id'] for row in second]
    assert Counter((row['stratum'], row['any_full_only_site']) for row in first) == {
        ('conflict', True): 4, ('conflict', False): 4,
        ('ordinary', True): 4, ('ordinary', False): 4}


def test_review_entry_hides_cell_assignment_but_keeps_exact_source_offsets():
    source = 'anchor ' * 900 + 'line one\nline two hiddenanswer'
    public = {'case_id': 'case-001', 'question': 'anchor',
              'websites': [{'index': 7, 'content': source, 'website': 'example'}]}
    gold = {'answers': [{'index': [7],
                         'answer_judge_keyword': ['line two hiddenanswer']}]}
    row = {'case_id': 'case-001', 'stratum': 'conflict',
           'any_full_only_site': True,
           'sites': [{'source_index': 7, 'full_only_site': True,
                      'any_full_hit': True, 'any_visible_hit': False}]}
    review, reveal = _entry(row, public, gold)
    assert 'stratum' not in review and 'full_only_case' not in review
    assert reveal['stratum'] == 'conflict' and reveal['full_only_case']
    assert 'hiddenanswer' in review['outside_window_excerpt']
    assert all(source[w['start']:w['end']] == w['text']
               for w in review['initial_windows'])
