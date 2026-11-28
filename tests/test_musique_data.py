"""Hosted contracts for MuSiQue preparation and retrieval diagnostics."""

import pytest

from hiveflow.musique_data import holder, partition_row, peer_view, select_groups
from hiveflow.musique_retrieval import (initial_peer_prompt_view, initial_peer_top1,
                                       paragraph_scores, ranked_indices)
from scripts.musique_profile import profile_case


def _row(answerable=True):
    return {
        'id': '2hop__sample', 'question': 'Which city hosted the 1984 games?',
        'paragraphs': [
            {'idx': 0, 'title': 'Sports', 'paragraph_text': 'The games took place in Los Angeles.',
             'is_supporting': answerable},
            {'idx': 1, 'title': 'Games', 'paragraph_text': 'The Olympics happened in 1984.',
             'is_supporting': answerable},
            {'idx': 2, 'title': 'Other', 'paragraph_text': 'The city is far away.',
             'is_supporting': False}],
        'answer': 'Los Angeles' if answerable else '',
        'answer_aliases': ['LA'] if answerable else [],
        'answerable': answerable,
        'question_decomposition': [
            {'id': 0, 'question': 'When?', 'answer': '1984', 'paragraph_support_idx': 1},
            {'id': 1, 'question': 'Where?', 'answer': 'Los Angeles', 'paragraph_support_idx': 0}]
            if answerable else []}


def test_projection_keeps_gold_out_of_policy_and_is_stable():
    public, gold = partition_row(_row(), 4)
    assert public == partition_row(_row(), 4)[0]
    assert public['case_id'] == gold['case_id']
    assert gold['support_idxs'] == [0, 1]
    assert all('is_supporting' not in p for p in public['paragraphs'])
    assert not {'answer', 'answerable', 'answer_aliases', 'question_decomposition',
                'group_id', 'hop_kind'} & public.keys()
    assert all(p['holder'].startswith('peer-') and len(p['root']) == 64
               for p in public['paragraphs'])


def test_pair_identity_changes_with_source_and_invalid_gold_is_rejected():
    public, _ = partition_row(_row(), 4)
    changed = _row(False)
    changed['paragraphs'][0]['paragraph_text'] = 'The games took place elsewhere.'
    assert partition_row(changed, 4)[0]['case_id'] != public['case_id']
    changed['paragraphs'][1]['idx'] = 0
    with pytest.raises(ValueError, match='duplicate'):
        partition_row(changed, 4)


def test_owner_and_group_selection_are_deterministic():
    assert holder('2hop__sample', 0, 4) == holder('2hop__sample', 0, 4)
    ids = {'2hop__a': '2hop', '2hop__b': '2hop',
           '3hop__a': '3hop', '4hop__a': '4hop'}
    counts = {'2hop': 1, '3hop': 1, '4hop': 1}
    assert select_groups(ids, counts, 'fixed') == select_groups(ids, counts, 'fixed')
    assert len(select_groups(ids, counts, 'fixed')) == 3


def test_each_peer_view_contains_only_its_own_paragraphs():
    public, _ = partition_row(_row(), 4)
    views = [peer_view(public, i) for i in range(4)]
    assert sum(len(view['paragraphs']) for view in views) == len(public['paragraphs'])
    assert all(p['holder'] == view['peer_id'] for view in views for p in view['paragraphs'])
    assert all(set(view) == {'case_id', 'question', 'peer_id', 'paragraphs'} for view in views)
    prompt_views = [initial_peer_prompt_view(public, i) for i in range(4)]
    assert all(len(view['paragraphs']) <= 1 for view in prompt_views)
    assert {p['idx'] for view in prompt_views for p in view['paragraphs']} == set(initial_peer_top1(public))
    with pytest.raises(ValueError, match='peer id'):
        peer_view(public, 4)


def test_ranker_and_profile_account_for_global_control():
    public, gold = partition_row(_row(), 4)
    scores = paragraph_scores(public['question'], public['paragraphs'])
    ranked = ranked_indices(public['paragraphs'], scores)
    assert sorted(ranked) == [0, 1, 2]
    assert len(initial_peer_top1(public)) == len({p['holder'] for p in public['paragraphs']})
    record = profile_case(public, gold)
    assert record['support_count'] == 2
    assert record['initial_support_recall'] <= record['support_count']
    assert record['global_topk_support_recall'] <= record['support_count']
    assert record['cross_peer_missing'] <= (record['support_holder_count'] >= 2)


def test_profile_rejects_mismatched_case_and_gold_outside_sources():
    public, gold = partition_row(_row(), 4)
    gold['case_id'] = 'different'
    with pytest.raises(ValueError, match='identity'):
        profile_case(public, gold)
    gold['case_id'] = public['case_id']
    gold['support_idxs'] = [1000]
    with pytest.raises(ValueError, match='outside'):
        profile_case(public, gold)
