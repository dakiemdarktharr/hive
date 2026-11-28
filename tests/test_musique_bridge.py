"""Hosted contracts for the no-model bridge-offer retrieval screen."""

import pytest

from hiveflow.musique_bridge import bridge_terms, global_topk, guided_selection
from hiveflow.musique_data import partition_row
from scripts.musique_bridge_screen import score_selection


def _public():
    row = {'id': '2hop__bridge-test', 'question': 'Which city hosted the games?',
           'answerable': True, 'answer': 'Belfast', 'answer_aliases': [],
           'question_decomposition': [], 'paragraphs': [
               {'idx': 0, 'title': 'Games', 'paragraph_text': 'The games were hosted by Clara Jones.',
                'is_supporting': True},
               {'idx': 1, 'title': 'Clara Jones', 'paragraph_text': 'Clara Jones lived in Belfast.',
                'is_supporting': True},
               {'idx': 2, 'title': 'Unrelated', 'paragraph_text': 'The mountains are far away.',
                'is_supporting': False}]}
    return partition_row(row, 4)


def test_guided_selection_is_deterministic_and_bounded():
    public, _ = _public()
    result = guided_selection(public, 2, 1.0, 24)
    assert result == guided_selection(public, 2, 1.0, 24)
    assert set(result['initial']) <= set(result['selected'])
    assert len(result['selected']) <= len(result['initial'])+2
    assert len(result['offers']) <= public['peer_count']*2
    central = guided_selection(public, 2, 1.0, 24,
                               initial_indices=global_topk(public, len(result['initial'])))
    assert len(central['selected']) <= len(result['initial'])+2
    with pytest.raises(ValueError, match='initial'):
        guided_selection(public, 2, 1.0, 24, initial_indices=[1000])


def test_term_extraction_does_not_use_unseen_paragraph():
    public, _ = _public()
    terms = bridge_terms(public['question'], public['paragraphs'], {0}, 24)
    assert 'clara' in terms and 'jones' in terms
    assert 'belfast' not in terms


def test_support_score_is_retrieval_only():
    _, gold = _public()
    score = score_selection([0], gold)
    assert score['support_hits'] == 1
    assert score['all_annotated_supports'] is False
    with pytest.raises(ValueError, match='budget'):
        guided_selection(_public()[0], -1, 1.0, 24)
