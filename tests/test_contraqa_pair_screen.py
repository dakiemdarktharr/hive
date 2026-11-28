"""Hosted contracts for the conditional, gold-only conflict pair screen."""

from scripts.contraqa_pair_screen import screen_case


def _case(second_holder='peer-1', bad=False):
    public = {'case_id': 'q', 'paragraphs': [
        {'paragraph_id': 0, 'holder': 'peer-0', 'text': 'left evidence'},
        {'paragraph_id': 1, 'holder': second_holder,
         'text': 'x' * 1100 + 'right evidence'}]}
    gold = {'case_id': 'q', 'question_type': 'boolean', 'answer_type': 'Conflict',
            'answers': [{'answer': 'yes', 'evidence_ids': [0]},
                        {'answer': 'no', 'evidence_ids': [1, 2] if bad else [1]}],
            'conflicting_answer_pairs': [[0, 1]],
            'evidences': [{'paragraph_id': 0, 'text': 'left evidence', 'label': 'Supports'},
                          {'paragraph_id': 1, 'text': 'right evidence', 'label': 'Refutes'}]}
    return public, gold


def test_cross_peer_pair_has_hidden_exact_witness():
    row = screen_case(*_case())
    assert row['eligible']
    witness = row['pairs'][0]['witness']
    assert witness['left']['holder'] == 'peer-0'
    assert witness['right']['holder'] == 'peer-1'
    assert witness['right']['start'] == 1100


def test_same_peer_and_broken_link_are_excluded():
    assert not screen_case(*_case(second_holder='peer-0'))['eligible']
    broken = screen_case(*_case(bad=True))
    assert broken['cross_holder_hidden']
    assert broken['invalid_answer_refs'] == [2]
    assert not broken['eligible']
