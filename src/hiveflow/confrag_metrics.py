"""Independent, dependency-free implementation of the pinned ConfRAG grading rules.

Reference: XaiverYuan/ConfRAG analysisResult/grade.py at
bc6421f3f1d6dbb9c18182e34990b51276555c7a. We verify the reference
source bytes but never execute downloaded research code. Outputs are called
official-formula metrics until independent parity evidence is recorded.
"""

from functools import lru_cache
import math


def _partition_status(predicted, gold):
    expected = {item for group in gold for item in group}
    actual = [item for group in predicted for item in group]
    if expected - set(actual):
        return 'Missing Elements'
    if set(actual) - expected:
        return 'Extra Elements'
    if len(set(actual)) != len(actual):
        return 'Duplicate Elements'
    return 'Normal'


def _nmi(predicted, gold):
    """Standard symmetric NMI for two partitions over the same source IDs."""
    universe = {item for group in gold for item in group}
    n = len(universe)
    if not n:
        return 0.0
    entropy_gold = -sum((len(g)/n)*math.log(len(g)/n) for g in gold if g)
    entropy_pred = -sum((len(g)/n)*math.log(len(g)/n) for g in predicted if g)
    denom = entropy_gold + entropy_pred
    if not denom:
        return 0.0  # This matches the reference one-cluster convention.
    mutual = 0.0
    for a in gold:
        pa = len(a)/n
        for b in predicted:
            intersection = len(set(a) & set(b))
            if intersection:
                joint = intersection/n
                mutual += joint*math.log(joint/(pa*len(b)/n))
    return 2*mutual/denom


def _keyword_matching(values, keyword_sets):
    """Maximum one-to-one keyword matches with the reference's skip-first ties."""
    @lru_cache(None)
    def solve(position, used):
        if position == len(values):
            return 0, ()
        best_count, best_pairs = solve(position+1, used)
        for j, keywords in enumerate(keyword_sets):
            if used & (1 << j) or not any(k in values[position] for k in keywords):
                continue
            count, pairs = solve(position+1, used | (1 << j))
            if count + 1 > best_count:
                best_count, best_pairs = count + 1, ((position, j),)+pairs
        return best_count, best_pairs
    count, pairs = solve(0, 0)
    return count, pairs


def grade(predicted, gold):
    """Return ConfRAG-formula NMI, answer/reason score and partition status."""
    answers = predicted['answers']
    truth = gold['answers']
    pred_groups = [group['index'] for group in answers]
    gold_groups = [group['index'] for group in truth]
    partition = _partition_status(pred_groups, gold_groups)
    nmi = _nmi(pred_groups, gold_groups) if partition == 'Normal' else 0.0
    count, matching = _keyword_matching(
        [group['answer'] for group in answers],
        [group['answer_judge_keyword'] for group in truth])
    denom = math.sqrt(len(answers)*len(truth)) if answers and truth else 0.0
    answer_score = count/denom if denom else 0.0
    reason_total = 0.0
    for pred_idx, gold_idx in matching:
        claimed = answers[pred_idx]['reason']
        reference = truth[gold_idx]['reason']
        if not claimed or not reference:
            continue
        reason_count, _ = _keyword_matching(
            claimed, [item['reason_judge_keyword'] for item in reference])
        reason_total += reason_count/math.sqrt(len(claimed)*len(reference))
    return {'NMI': nmi, 'answerScore': answer_score,
            'reasonScore': reason_total/denom if denom else 0.0,
            'badPartition': partition}
