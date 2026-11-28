"""Data-boundary contracts for the research-use ConfRAG adapter."""

from copy import deepcopy

from scripts.confrag_prepare import _eligible, _jsonl_rows, _norm_question, _records


CONFIG = {'websites_per_case': 5, 'website_salt': 'frozen-site-selection'}


def _row():
    return {'id': 42, 'question': 'Which year?', 'contradicts': True,
            'websites': [{'index': i, 'content': f'Original source {i}',
                          'website': f'https://example.org/{i}',
                          'answer': f'private annotation {i}',
                          'reason': ['private reason'], 'trust_score': 5}
                         for i in range(6)],
            'answers': [
                {'answer': 'Alpha', 'index': [0, 1, 2],
                 'reason': [{'reason_judge_keyword': ['a']}],
                 'answer_judge_keyword': ['alpha']},
                {'answer': 'Beta', 'index': [3, 4, 5],
                 'reason': [{'reason_judge_keyword': ['b']}],
                 'answer_judge_keyword': ['beta']}],
            'from': 'private annotation'}


def test_site_selection_ignores_answer_labels_and_public_projection_hides_them():
    row = _row()
    selected, reason = _eligible(row, CONFIG)
    assert reason is None and len(selected['sites']) == 5
    changed = deepcopy(row)
    changed['answers'][0]['answer'] = 'Secret different gold'
    changed['answers'][0]['answer_judge_keyword'] = ['secret']
    selected2, reason2 = _eligible(changed, CONFIG)
    assert reason2 is None
    assert [s['index'] for s in selected['sites']] == [s['index'] for s in selected2['sites']]
    public, official, gold = _records(row, selected)
    assert set(public) == {'case_id', 'question', 'websites'}
    assert all(set(site) == {'index', 'content', 'website'} for site in public['websites'])
    assert 'contradicts' not in public and 'answers' not in public
    assert official['target_clusters'] == len(gold['answers']) == 2
    assert set(gold['selected_indices']) == {site['index'] for site in public['websites']}


def test_conflict_lost_by_source_selection_is_excluded_before_freeze():
    row = _row()
    row['answers'] = [{'answer': 'Alpha', 'index': [0, 1, 2, 3, 4, 5]}]
    selected, reason = _eligible(row, CONFIG)
    assert selected is None and reason == 'conflict_not_visible_in_five_sites'


def test_duplicate_or_unassigned_source_is_not_silently_scored():
    row = _row()
    row['websites'][1]['index'] = row['websites'][0]['index']
    assert _eligible(row, CONFIG)[1] == 'malformed_websites'
    row = _row()
    row['answers'][0]['index'] = [0, 1]
    row['answers'][1]['index'] = [3, 4]
    assert _eligible(row, CONFIG)[1] == 'selected_sites_not_partitioned'


def test_exact_question_duplicates_normalize_before_split():
    assert _norm_question('Which YEAR?') == _norm_question('which year!!')


def test_jsonl_preserves_unicode_line_separator_inside_web_content():
    payload = ('{"id":1,"content":"first\u2028second"}\n'
               '{"id":2,"content":"third"}\n').encode('utf-8')
    rows = _jsonl_rows(payload)
    assert [row['id'] for row in rows] == [1, 2]
    assert rows[0]['content'] == 'first\u2028second'
