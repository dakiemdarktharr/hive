"""Scorer isolation and grouped-split checks, run by Colab contracts."""

from hiveflow.contraqa_data import partition_row, split_topics


def _row(case_id, topic_id):
    return {'question_id': case_id, 'topic_id': topic_id, 'question': 'Is this true?',
            'paragraphs': ['A first passage.', 'A second passage.'],
            'evidences': [{'text': 'A first passage.', 'label': 'Supports', 'paragraph_id': 0}],
            'answers': [{'answer': True, 'evidence_ids': [0]}],
            'conflicting_answer_pairs': [], 'answer_type': 'boolean',
            'question_type': 'boolean'}


def test_policy_has_only_question_and_source_text():
    public, gold = partition_row(_row('q1', 'topic1'), 4)
    assert set(public) == {'case_id', 'question', 'peer_count', 'paragraphs'}
    assert all(set(p) == {'paragraph_id', 'holder', 'root', 'text'}
               for p in public['paragraphs'])
    assert gold['evidences'][0]['label'] == 'Supports'
    assert gold['answers'][0]['answer'] is True


def test_grouped_split_keeps_every_topic_in_one_partition():
    rows = [_row('a1', 'a'), _row('b1', 'b'), _row('a2', 'a'), _row('c1', 'c')]
    split = split_topics(rows, 1, 'fixed-salt')
    assert sorted(split['development'] + split['confirmation']) == list(range(4))
    assert not set(split['development']).intersection(split['confirmation'])
    assert (0 in split['development']) == (2 in split['development'])
