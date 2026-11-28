from hiveflow.confrag_windows import bounded_windows, validate_windows


def test_relevant_window_after_long_boilerplate_is_found():
    case = {'question': 'Which year did the 80th Regiment form?', 'websites': [
        {'index': 7, 'content': 'irrelevant text. ' * 150 +
         'The 80th Regiment of Foot was formed in May 1758. ' +
         'other words ' * 100}]}
    windows = bounded_windows(case)
    assert len(windows) == 2
    assert any('May 1758' in w['text'] for w in windows)
    assert validate_windows(case, windows)
    assert all(len(w['text']) <= 720 for w in windows)


def test_only_public_fields_affect_selection():
    case = {'question': 'Where is the city?', 'websites': [
        {'index': 1, 'content': 'City is in the north. ' * 80}],
        'answers': ['secret gold'], 'target_clusters': 3}
    expected = bounded_windows(case)
    case['answers'] = ['different secret gold']
    case['target_clusters'] = 1
    assert bounded_windows(case) == expected


def test_reject_modified_or_duplicate_windows():
    case = {'question': 'Why?', 'websites': [{'index': 2, 'content': 'source words'}]}
    windows = bounded_windows(case)
    assert len(windows) == 1
    try:
        validate_windows(case, windows + windows)
        assert False
    except ValueError:
        pass
    windows[0]['text'] = 'incorrect'
    try:
        validate_windows(case, windows)
        assert False
    except ValueError:
        pass


def test_prose_rank_avoids_navigation_without_changing_source_offsets():
    case = {'question': 'What caused the housing crisis?', 'websites': [
        {'index': 4, 'content':
         ('Housing crisis?\n' + '[housing crisis](https://example.com/menu)\n') * 17 +
         'Before the crisis, lenders issued risky subprime mortgages. '
         'Defaults on those mortgages helped cause the housing crisis.'}]}
    windows = bounded_windows(case, width=720, overlap=80, per_site=1,
                              ranking='prose')
    assert len(windows) == 1
    assert 'risky subprime mortgages' in windows[0]['text']
    assert validate_windows(case, windows)


def test_prose_ranking_does_not_look_at_gold():
    case = {'question': 'Which cause?', 'websites': [
        {'index': 1, 'content': 'A long source paragraph describing the cause. '*30}],
        'answers': ['hidden label']}
    expected = bounded_windows(case, ranking='prose')
    case['answers'] = ['different gold label']
    assert bounded_windows(case, ranking='prose') == expected
