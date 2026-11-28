"""Known HotpotQA joint-score edge cases from the official evaluator formula."""

from scripts.hotpot_obligation_score_audit import metrics


def test_joint_f1_uses_joint_precision_recall_not_product_of_f1s():
    prediction = {'answer': 'Oslo Norway',
                  'citations': [{'title': 'Mira', 'index': 0}]}
    gold = {'answer': 'Oslo', 'supporting_facts': {
        'title': ['Mira', 'Oslo'], 'sent_id': [0, 1]}}
    row = metrics(prediction, gold)
    assert row['answer_f1'] == 2/3
    assert row['support_f1'] == 2/3
    assert row['joint_f1'] == .5
    assert row['joint_f1'] != row['answer_f1'] * row['support_f1']


def test_yes_no_mismatch_has_zero_answer_f1():
    row = metrics({'answer': 'yes', 'citations': []},
                  {'answer': 'no', 'supporting_facts': {'title': [], 'sent_id': []}})
    assert row['answer_em'] == 0
    assert row['answer_f1'] == 0
