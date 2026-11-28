import math

from hiveflow.confrag_metrics import grade


def _gold():
    return {'answers': [
        {'index': [1, 2], 'answer_judge_keyword': ['alpha'],
         'reason': [{'reason_judge_keyword': ['first']}]},
        {'index': [3], 'answer_judge_keyword': ['beta'],
         'reason': [{'reason_judge_keyword': ['second']}]}]}


def test_exact_partition_and_keyword_coverage():
    predicted = {'answers': [
        {'index': [1, 2], 'answer': 'alpha', 'reason': ['first']},
        {'index': [3], 'answer': 'beta', 'reason': ['second']}]}
    got = grade(predicted, _gold())
    assert got['badPartition'] == 'Normal'
    assert math.isclose(got['NMI'], 1)
    assert got['answerScore'] == 1
    assert got['reasonScore'] == 1


def test_empty_failure_and_one_cluster_convention():
    got = grade({'answers': []}, _gold())
    assert got == {'NMI': 0, 'answerScore': 0,
                   'reasonScore': 0, 'badPartition': 'Missing Elements'}
    ordinary = {'answers': [{'index': [1, 2, 3],
                             'answer_judge_keyword': ['same'],
                             'reason': [{'reason_judge_keyword': ['why']}]}]}
    pred = {'answers': [{'index': [1, 2, 3], 'answer': 'same',
                         'reason': ['why']}]}
    got = grade(pred, ordinary)
    assert got['NMI'] == 0
    assert got['answerScore'] == 1
    assert got['reasonScore'] == 1


def test_missing_source_zeroes_nmi_but_not_answer_match():
    predicted = {'answers': [
        {'index': [1, 2], 'answer': 'alpha', 'reason': ['first']}]}
    got = grade(predicted, _gold())
    assert got['badPartition'] == 'Missing Elements'
    assert got['NMI'] == 0
    assert math.isclose(got['answerScore'], 1/math.sqrt(2))
